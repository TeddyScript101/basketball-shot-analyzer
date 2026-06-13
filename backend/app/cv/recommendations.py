from dataclasses import dataclass
from .pose_analyzer import ShootingMetrics


@dataclass
class Recommendation:
    text: str
    metric_key: str
    priority: int  # 1=high, 2=medium, 3=low (positive)


def generate_recommendations(metrics: ShootingMetrics) -> list[Recommendation]:
    recs: list[Recommendation] = []

    # Release angle: multi-condition
    if metrics.release_angle is not None:
        angle = metrics.release_angle
        if angle < 40:
            recs.append(Recommendation(
                text=(
                    f"Release angle is too flat at {angle:.0f}°. "
                    "Aim for a 45-55° arc by releasing the ball higher above your head. "
                    "A flat shot has less margin at the basket rim."
                ),
                metric_key="release_angle",
                priority=1,
            ))
        elif angle < 45:
            recs.append(Recommendation(
                text=(
                    f"Increase release angle by {45 - angle:.0f}° — currently {angle:.0f}°. "
                    "Slightly higher release (45-55°) improves entry angle into the basket."
                ),
                metric_key="release_angle",
                priority=2,
            ))
        elif angle > 60:
            recs.append(Recommendation(
                text=(
                    f"Release angle of {angle:.0f}° is too high. "
                    "Overly looping shots lose velocity and consistency. Target 45-55°."
                ),
                metric_key="release_angle",
                priority=2,
            ))

    # Knee bend: multi-condition
    if metrics.knee_angle_at_setup is not None:
        angle = metrics.knee_angle_at_setup
        if angle > 130:
            recs.append(Recommendation(
                text=(
                    f"Insufficient knee bend detected ({angle:.0f}°). "
                    "Deeper squat (90-120°) generates leg drive that reduces arm load and improves consistency."
                ),
                metric_key="knee_angle",
                priority=1,
            ))
        elif angle < 65:
            recs.append(Recommendation(
                text=(
                    f"Very deep knee bend ({angle:.0f}°) can compromise balance at release. "
                    "Aim for 70-120° for power with stability."
                ),
                metric_key="knee_angle",
                priority=2,
            ))

    # Simple threshold checks: (value, threshold, compare_op, text_fn, metric_key, priority)
    simple_checks = [
        (
            metrics.elbow_angle_at_release,
            140, "lt",
            lambda v: (
                f"Arm not fully extending through the shot ({v:.0f}° at release). "
                "Drive the elbow toward full extension (155-175°) for maximum power transfer."
            ),
            "elbow_angle", 1,
        ),
        (
            metrics.shoulder_alignment,
            5.0, "gt",
            lambda v: (
                f"Shoulders are uneven (deviation: {v:.1f}). "
                "Level shoulders keep your shot aligned and reduce lateral drift."
            ),
            "shoulder_alignment", 2,
        ),
        (
            metrics.release_consistency,
            65.0, "lt",
            lambda v: (
                f"Release consistency score is low ({v:.0f}/100). "
                "Practice form shooting from 3 feet with slow, deliberate repetitions "
                "to build a repeatable muscle-memory release."
            ),
            "consistency", 1,
        ),
        (
            metrics.jump_height_estimate,
            0.02, "lt",
            lambda _: (
                "Minimal vertical detected. Incorporating leg drive into your shot "
                "reduces reliance on arm strength and improves arc."
            ),
            "jump_height", 3,
        ),
    ]

    for value, threshold, op, text_fn, key, priority in simple_checks:
        if value is None:
            continue
        triggered = (op == "lt" and value < threshold) or (op == "gt" and value > threshold)
        if triggered:
            recs.append(Recommendation(text=text_fn(value), metric_key=key, priority=priority))

    if not recs:
        recs.append(Recommendation(
            text=(
                "Excellent shooting mechanics! All key metrics are within ideal ranges. "
                "Focus on maintaining this form under defensive pressure and track "
                "session-over-session consistency."
            ),
            metric_key="overall",
            priority=3,
        ))

    return sorted(recs, key=lambda r: r.priority)
