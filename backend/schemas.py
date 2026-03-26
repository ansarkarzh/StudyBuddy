"""Pydantic v2 schemas for request validation and response serialization."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ── Auth / User ──────────────────────────────────────────────


class UserCreate(BaseModel):
    """Schema for user registration."""

    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=6)
    grade: Optional[str] = None
    school: Optional[str] = None


class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Public user data returned by the API."""

    id: int
    email: str
    name: str
    grade: Optional[str] = None
    school: Optional[str] = None
    created_at: datetime
    streak_days: int

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


# ── Tasks ────────────────────────────────────────────────────


class TaskCreate(BaseModel):
    """Schema for creating a new task."""

    title: str = Field(..., min_length=1, max_length=200)
    subject: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class TaskUpdate(BaseModel):
    """Schema for updating an existing task (all fields optional)."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    subject: Optional[str] = None
    due_date: Optional[datetime] = None
    is_done: Optional[bool] = None
    priority: Optional[str] = Field(default=None, pattern="^(low|medium|high)$")


class TaskResponse(BaseModel):
    """Task data returned by the API."""

    id: int
    user_id: int
    title: str
    subject: Optional[str] = None
    due_date: Optional[datetime] = None
    is_done: bool
    created_at: datetime
    priority: str

    model_config = {"from_attributes": True}


# ── Schedule / Lessons ───────────────────────────────────────


class LessonCreate(BaseModel):
    """Schema for adding a lesson to the schedule."""

    day_of_week: int = Field(..., ge=0, le=6)
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    subject: str = Field(..., min_length=1, max_length=100)
    teacher: Optional[str] = None
    room: Optional[str] = None
    lesson_type: Optional[str] = None


class LessonUpdate(BaseModel):
    """Schema for updating a lesson (all fields optional)."""

    day_of_week: Optional[int] = Field(default=None, ge=0, le=6)
    start_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    end_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    subject: Optional[str] = Field(default=None, min_length=1, max_length=100)
    teacher: Optional[str] = None
    room: Optional[str] = None
    lesson_type: Optional[str] = None


class LessonResponse(BaseModel):
    """Lesson data returned by the API."""

    id: int
    user_id: int
    day_of_week: int
    start_time: str
    end_time: str
    subject: str
    teacher: Optional[str] = None
    room: Optional[str] = None
    lesson_type: Optional[str] = None

    model_config = {"from_attributes": True}


# ── Pomodoro Timer ───────────────────────────────────────────


class PomodoroSessionCreate(BaseModel):
    """Schema for logging a completed pomodoro session."""

    duration_minutes: float = Field(..., gt=0)
    mode: str = Field(default="focus", pattern="^(focus|short_break|long_break)$")
    completed: bool = True


class PomodoroSessionResponse(BaseModel):
    """Pomodoro session data returned by the API."""

    id: int
    user_id: int
    started_at: datetime
    duration_minutes: float
    mode: str
    completed: bool

    model_config = {"from_attributes": True}


class TimerStats(BaseModel):
    """Aggregated timer statistics for the current day."""

    sessions_today: int
    focus_minutes_today: float


# ── Progress ─────────────────────────────────────────────────


class ProgressStats(BaseModel):
    """Aggregated progress statistics for the user."""

    tasks_done_total: int
    tasks_done_week: int
    study_hours_week: float
    study_hours_per_day: list[float] = Field(
        default_factory=lambda: [0.0] * 7,
        description="Study hours for each day of the current week (Mon–Sun)",
    )
    streak_days: int
    subjects_progress: dict[str, float] = Field(
        default_factory=dict,
        description="Mapping of subject → completion percentage (0–100)",
    )


# ── Achievements ─────────────────────────────────────────────


class AchievementResponse(BaseModel):
    """Achievement data returned by the API."""

    id: int
    user_id: int
    title: str
    emoji: Optional[str] = None
    earned_at: datetime

    model_config = {"from_attributes": True}
