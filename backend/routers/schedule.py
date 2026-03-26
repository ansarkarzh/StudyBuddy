"""CRUD endpoints for the user's weekly lesson schedule."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Lesson, User
from schemas import LessonCreate, LessonResponse, LessonUpdate

router = APIRouter(prefix="/schedule", tags=["schedule"])


@router.get("/", response_model=list[LessonResponse])
def list_lessons(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Lesson]:
    """Return all lessons for the current user, ordered by day and start time."""
    return (
        db.query(Lesson)
        .filter(Lesson.user_id == current_user.id)
        .order_by(Lesson.day_of_week, Lesson.start_time)
        .all()
    )


@router.get("/{day}", response_model=list[LessonResponse])
def get_lessons_by_day(
    day: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Lesson]:
    """Return lessons for a specific day of the week (0=Mon, 6=Sun).

    Raises:
        HTTPException 400: If ``day`` is outside the 0–6 range.
    """
    if day < 0 or day > 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="day must be between 0 (Monday) and 6 (Sunday)",
        )
    return (
        db.query(Lesson)
        .filter(Lesson.user_id == current_user.id, Lesson.day_of_week == day)
        .order_by(Lesson.start_time)
        .all()
    )


@router.post("/", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
def create_lesson(
    lesson_data: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Lesson:
    """Add a new lesson to the current user's schedule."""
    new_lesson = Lesson(
        user_id=current_user.id,
        day_of_week=lesson_data.day_of_week,
        start_time=lesson_data.start_time,
        end_time=lesson_data.end_time,
        subject=lesson_data.subject,
        teacher=lesson_data.teacher,
        room=lesson_data.room,
        lesson_type=lesson_data.lesson_type,
    )
    db.add(new_lesson)
    db.commit()
    db.refresh(new_lesson)
    return new_lesson


@router.put("/{lesson_id}", response_model=LessonResponse)
def update_lesson(
    lesson_id: int,
    lesson_data: LessonUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Lesson:
    """Update an existing lesson.

    Raises:
        HTTPException 404: If the lesson does not exist or belongs to another user.
    """
    lesson = (
        db.query(Lesson)
        .filter(Lesson.id == lesson_id, Lesson.user_id == current_user.id)
        .first()
    )
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")

    update_fields = lesson_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(lesson, field, value)

    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Delete a lesson by id.

    Raises:
        HTTPException 404: If the lesson does not exist or belongs to another user.
    """
    lesson = (
        db.query(Lesson)
        .filter(Lesson.id == lesson_id, Lesson.user_id == current_user.id)
        .first()
    )
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")

    db.delete(lesson)
    db.commit()
