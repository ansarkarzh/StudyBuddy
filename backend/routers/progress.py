"""Progress statistics and achievements endpoints."""

from datetime import datetime, timedelta
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Achievement, PomodoroSession, Task, User
from schemas import AchievementResponse, ProgressStats

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/stats", response_model=ProgressStats)
def get_progress_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProgressStats:
    """Return aggregated progress statistics for the current user.

    Includes:
    - Total completed tasks
    - Tasks completed this week
    - Study hours this week (total and per-day breakdown)
    - Current streak in days
    - Per-subject completion percentage
    """
    now = datetime.utcnow()

    # ── Monday of the current week (ISO weekday: Mon=0) ──
    today_weekday = now.weekday()  # 0=Mon … 6=Sun
    start_of_week = (now - timedelta(days=today_weekday)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    # ── Tasks stats ──────────────────────────────────────
    all_tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
    tasks_done_total = sum(1 for t in all_tasks if t.is_done)

    # Tasks done this week (based on due_date or created_at falling in the week)
    tasks_done_week = sum(
        1
        for t in all_tasks
        if t.is_done and t.created_at and t.created_at >= start_of_week
    )

    # ── Subject completion ───────────────────────────────
    subjects: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "done": 0})
    for t in all_tasks:
        subj = t.subject or "Other"
        subjects[subj]["total"] += 1
        if t.is_done:
            subjects[subj]["done"] += 1

    subjects_progress: dict[str, float] = {}
    for subj, counts in subjects.items():
        if counts["total"] > 0:
            subjects_progress[subj] = round(
                counts["done"] / counts["total"] * 100, 1
            )

    # ── Study hours (focus sessions) this week ───────────
    week_sessions = (
        db.query(PomodoroSession)
        .filter(
            PomodoroSession.user_id == current_user.id,
            PomodoroSession.mode == "focus",
            PomodoroSession.completed == True,  # noqa: E712
            PomodoroSession.started_at >= start_of_week,
        )
        .all()
    )

    study_hours_week = round(
        sum(s.duration_minutes for s in week_sessions) / 60.0, 2
    )

    # Per-day breakdown (Mon=index 0, Sun=index 6)
    study_hours_per_day: list[float] = [0.0] * 7
    for s in week_sessions:
        day_idx = s.started_at.weekday()  # 0=Mon
        study_hours_per_day[day_idx] += s.duration_minutes / 60.0
    study_hours_per_day = [round(h, 2) for h in study_hours_per_day]

    return ProgressStats(
        tasks_done_total=tasks_done_total,
        tasks_done_week=tasks_done_week,
        study_hours_week=study_hours_week,
        study_hours_per_day=study_hours_per_day,
        streak_days=current_user.streak_days,
        subjects_progress=subjects_progress,
    )


@router.get("/achievements", response_model=list[AchievementResponse])
def list_achievements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Achievement]:
    """Return all achievements earned by the current user, newest first."""
    return (
        db.query(Achievement)
        .filter(Achievement.user_id == current_user.id)
        .order_by(Achievement.earned_at.desc())
        .all()
    )
