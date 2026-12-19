import os
import re
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..db.session import get_db
from ..core.dependencies import get_current_user
from ..core.config import settings
from ..models.user import User
from ..models.video import Video
from ..models.analysis import Analysis
from ..schemas.analysis import AnalysisResponse, AnalysisListItem
from ..services.analysis_service import new_pose_image_path

LEGACY_POSE_IMAGE_RE = re.compile(r"^analysis_\d+_pose\.jpg$", re.IGNORECASE)

router = APIRouter(prefix="/analyses", tags=["Analyses"])


def _user_analyses_query(user_id: int):
    return (
        select(Analysis)
        .join(Video, Analysis.video_id == Video.id)
        .where(Video.user_id == user_id)
    )


@router.get("", response_model=list[AnalysisListItem])
async def list_analyses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        _user_analyses_query(current_user.id)
        .options(selectinload(Analysis.video))
        .order_by(Analysis.created_at.desc())
    )
    analyses = result.scalars().all()

    return [
        AnalysisListItem(
            id=a.id,
            video_id=a.video_id,
            score=a.score,
            created_at=a.created_at,
            video_filename=a.video.original_filename if a.video else None,
        )
        for a in analyses
    ]


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        _user_analyses_query(current_user.id)
        .where(Analysis.id == analysis_id)
        .options(
            selectinload(Analysis.metrics),
            selectinload(Analysis.recommendations),
            selectinload(Analysis.video),
        )
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    # Pose images used to be named analysis_{id}_pose.jpg, which anyone could
    # enumerate under the public /uploads mount. Move them to a random name the
    # first time their owner opens the analysis.
    if (
        analysis.pose_image_path
        and LEGACY_POSE_IMAGE_RE.match(os.path.basename(analysis.pose_image_path))
        and os.path.exists(analysis.pose_image_path)
    ):
        new_path = new_pose_image_path()
        os.replace(analysis.pose_image_path, new_path)
        analysis.pose_image_path = new_path
        await db.commit()

    response = AnalysisResponse.model_validate(analysis)
    if analysis.pose_image_path and os.path.exists(analysis.pose_image_path):
        filename = os.path.basename(analysis.pose_image_path)
        base = str(request.base_url).rstrip("/")
        response.pose_image_url = f"{base}/uploads/{filename}"
    return response
