"""SQLAlchemy ORM models for StudyBuddy."""

import enum
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Enum,
)
from sqlalchemy.orm import relationship

from database import Base


class PriorityLevel(str, enum.Enum):
    """Task priority levels."""

    low = "low"
    medium = "medium"
    high = "high"


class PomodoroMode(str, enum.Enum):
    """Pomodoro session modes."""

    focus = "focus"
    short_break = "short_break"
    long_break = "long_break"


class User(Base):
    """Registered user of StudyBuddy."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    grade = Column(String, nullable=True)
    school = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    streak_days = Column(Integer, default=0)

    tasks = relationship("Task", back_populates="owner", cascade="all, delete-orphan")
    lessons = relationship("Lesson", back_populates="owner", cascade="all, delete-orphan")
    pomodoro_sessions = relationship(
        "PomodoroSession", back_populates="owner", cascade="all, delete-orphan"
    )
    achievements = relationship(
        "Achievement", back_populates="owner", cascade="all, delete-orphan"
    )


class Task(Base):
    """A homework / study task belonging to a user."""

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    subject = Column(String, nullable=True)
    due_date = Column(DateTime, nullable=True)
    is_done = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    priority = Column(Enum(PriorityLevel), default=PriorityLevel.medium)

    owner = relationship("User", back_populates="tasks")


class Lesson(Base):
    """A recurring lesson in the user's weekly schedule."""

    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # 0=Mon … 6=Sun
    start_time = Column(String, nullable=False)  # "HH:MM"
    end_time = Column(String, nullable=False)  # "HH:MM"
    subject = Column(String, nullable=False)
    teacher = Column(String, nullable=True)
    room = Column(String, nullable=True)
    lesson_type = Column(String, nullable=True)  # e.g. "lecture", "seminar"

    owner = relationship("User", back_populates="lessons")


class PomodoroSession(Base):
    """A single pomodoro timer session."""

    __tablename__ = "pomodoro_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    duration_minutes = Column(Float, nullable=False)
    mode = Column(Enum(PomodoroMode), default=PomodoroMode.focus)
    completed = Column(Boolean, default=True)

    owner = relationship("User", back_populates="pomodoro_sessions")


class Achievement(Base):
    """An achievement / badge earned by a user."""

    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    emoji = Column(String, nullable=True)
    earned_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="achievements")
