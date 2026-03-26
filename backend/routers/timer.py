"""Pomodoro timer session logging and stats endpoints."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from auth import get_current_user
from database import get_db
from models import PomodoroSession, User
from schemas import PomodoroSessionCreate, PomodoroSessionResponse, TimerStats

router = APIRouter(prefix="/timer", tags=["timer"])


@router.post("/session", response_model=PomodoroSessionResponse, status_code=201)
def log_session(
    session_data: PomodoroSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PomodoroSession:
    """Log a completed pomodoro session for the current user."""
    new_session = PomodoroSession(
        user_id=current_user.id,
        duration_minutes=session_data.duration_minutes,
        mode=session_data.mode,
        completed=session_data.completed,
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session


@router.get("/sessions", response_model=list[PomodoroSessionResponse])
def list_sessions(
    date: Optional[str] = Query(
        default=None,
        description="Filter by date in YYYY-MM-DD format",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[PomodoroSession]:
    """Return the current user's pomodoro sessions.

    Optionally filter by a specific date (``?date=YYYY-MM-DD``).
    """
    query = db.query(PomodoroSession).filter(PomodoroSession.user_id == current_user.id)

    if date:
        target = datetime.strptime(date, "%Y-%m-%d")
        start = target.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        query = query.filter(
            PomodoroSession.started_at >= start,
            PomodoroSession.started_at < end,
        )

    return query.order_by(PomodoroSession.started_at.desc()).all()


@router.get("/stats", response_model=TimerStats)
def get_timer_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TimerStats:
    """Return today's session count and total focus minutes for the current user."""
    now = datetime.utcnow()
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)

    today_sessions = (
        db.query(PomodoroSession)
        .filter(
            PomodoroSession.user_id == current_user.id,
            PomodoroSession.started_at >= start_of_day,
            PomodoroSession.started_at < end_of_day,
        )
        .all()
    )

    sessions_today = len(today_sessions)
    focus_minutes_today = sum(
        s.duration_minutes for s in today_sessions if s.mode == "focus" and s.completed
    )

    return TimerStats(
        sessions_today=sessions_today,
        focus_minutes_today=round(focus_minutes_today, 1),
    )
