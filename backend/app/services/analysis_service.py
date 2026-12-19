import os
import time
import asyncio
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..db.session import AsyncSessionLocal
from ..models.video import Video, VideoStatus
from ..models.analysis import Analysis, Metric, Recommendation
from ..cv.pose_analyzer import PoseAnalyzer, METRIC_IDEAL_RANGES
from ..cv.recommendations import generate_recommendations
from ..core.config import settings

_analysis_semaphore = asyncio.Semaphore(2)


_r = METRIC_IDEAL_RANGES
METRIC_DEFINITIONS = [
    {"key": "release_angle",       "name": "Release Angle",         "unit": "degrees",    "ideal_min": _r["release_angle"][0], "ideal_max": _r["release_angle"][1], "attr": "release_angle"},
    {"key": "elbow_angle",         "name": "Elbow Angle at Release", "unit": "degrees",    "ideal_min": _r["elbow_angle"][0],   "ideal_max": _r["elbow_angle"][1],   "attr": "elbow_angle_at_release"},
    {"key": "knee_angle",          "name": "Knee Bend at Setup",     "unit": "degrees",    "ideal_min": _r["knee_angle"][0],    "ideal_max": _r["knee_angle"][1],    "attr": "knee_angle_at_setup"},
    {"key": "shoulder_alignment",  "name": "Shoulder Alignment",     "unit": "deviation",  "ideal_min": _r["shoulder"][0],      "ideal_max": _r["shoulder"][1],      "attr": "shoulder_alignment"},
    {"key": "shot_duration",       "name": "Shot Duration",          "unit": "seconds",    "ideal_min": 0.4,                    "ideal_max": 0.9,                    "attr": "shot_duration_seconds"},
    {"key": "jump_height",         "name": "Jump Height Estimate",   "unit": "normalized", "ideal_min": 0.02,                   "ideal_max": 0.18,                   "attr": "jump_height_estimate"},
    {"key": "release_consistency", "name": "Motion Smoothness",      "unit": "score",      "ideal_min": _r["consistency"][0],   "ideal_max": _r["consistency"][1],   "attr": "release_consistency"},
]


async def run_analysis(video_id: int) -> None:
    """Background task: run CV analysis and persist results."""
    async with AsyncSessionLocal() as db:
        await _run_analysis_in_session(video_id, db)


async def _run_analysis_in_session(video_id: int, db: AsyncSession) -> None:
    result = await db.execute(select(Video).where(Video.id == video_id))
    video = result.scalar_one_or_none()
    if not video:
        return

    video.status = VideoStatus.PROCESSING
    await db.commit()

    analysis = Analysis(video_id=video_id)
    db.add(analysis)
    await db.flush()

    t_start = time.monotonic()
    try:
        loop = asyncio.get_event_loop()
        async with _analysis_semaphore:
            shooting_metrics = await loop.run_in_executor(
                None, _run_cv_analysis, video.file_path
            )

        analysis.score = shooting_metrics.overall_score
        analysis.shooting_arm = shooting_metrics.shooting_arm
        analysis.frames_analyzed = shooting_metrics.frames_analyzed
        analysis.processing_time_seconds = round(time.monotonic() - t_start, 2)

        # Generate pose visualization image (non-fatal)
        try:
            pose_image_path = new_pose_image_path()
            with PoseAnalyzer() as viz_analyzer:
                saved = viz_analyzer.generate_pose_image(shooting_metrics, pose_image_path)
            if saved:
                analysis.pose_image_path = pose_image_path
        except Exception as pose_exc:
            print(f"[WARN] pose image generation failed (non-fatal): {pose_exc}")

        for defn in METRIC_DEFINITIONS:
            value = getattr(shooting_metrics, defn["attr"], None)
            if value is not None:
                db.add(Metric(
                    analysis_id=analysis.id,
                    metric_name=defn["name"],
                    metric_value=value,
                    metric_unit=defn["unit"],
                    ideal_min=defn["ideal_min"],
                    ideal_max=defn["ideal_max"],
                ))

        recs = generate_recommendations(shooting_metrics)
        for rec in recs:
            db.add(Recommendation(
                analysis_id=analysis.id,
                recommendation_text=rec.text,
                metric_key=rec.metric_key,
                priority=rec.priority,
            ))

        video.status = VideoStatus.COMPLETE

    except Exception as exc:
        analysis.error_message = str(exc)
        analysis.processing_time_seconds = round(time.monotonic() - t_start, 2)
        video.status = VideoStatus.FAILED

    await db.commit()


def _run_cv_analysis(file_path: str):
    """Synchronous CV work executed in a thread pool."""
    with PoseAnalyzer() as analyzer:
        return analyzer.analyze_video(file_path)


def new_pose_image_path() -> str:
    # /uploads is public: names must not be guessable from sequential analysis ids
    return os.path.join(settings.UPLOAD_DIR, f"pose_{uuid.uuid4().hex}.jpg")
