"""CRUD endpoints for user tasks."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Task, User
from schemas import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=list[TaskResponse])
def list_tasks(
    filter: Optional[str] = Query(
        default="all",
        pattern="^(today|week|done|all)$",
        description="Filter tasks: today, week, done, or all",
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Task]:
    """Return the current user's tasks with optional filtering.

    Filters:
    - ``all`` — every task (default)
    - ``today`` — tasks due today
    - ``week`` — tasks due within the next 7 days
    - ``done`` — only completed tasks
    """
    query = db.query(Task).filter(Task.user_id == current_user.id)

    now = datetime.utcnow()

    if filter == "today":
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        query = query.filter(Task.due_date >= start_of_day, Task.due_date < end_of_day)
    elif filter == "week":
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_week = start_of_day + timedelta(days=7)
        query = query.filter(Task.due_date >= start_of_day, Task.due_date < end_of_week)
    elif filter == "done":
        query = query.filter(Task.is_done == True)  # noqa: E712

    return query.order_by(Task.due_date.asc().nullslast(), Task.created_at.desc()).all()


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Create a new task for the current user."""
    new_task = Task(
        user_id=current_user.id,
        title=task_data.title,
        subject=task_data.subject,
        due_date=task_data.due_date,
        priority=task_data.priority,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Update an existing task (title, subject, due_date, is_done, priority).

    Raises:
        HTTPException 404: If the task does not exist or belongs to another user.
    """
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    update_fields = task_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Delete a task by id.

    Raises:
        HTTPException 404: If the task does not exist or belongs to another user.
    """
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    db.delete(task)
    db.commit()


@router.patch("/{task_id}/toggle", response_model=TaskResponse)
def toggle_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Task:
    """Toggle the ``is_done`` status of a task.

    Raises:
        HTTPException 404: If the task does not exist or belongs to another user.
    """
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    task.is_done = not task.is_done
    db.commit()
    db.refresh(task)
    return task
