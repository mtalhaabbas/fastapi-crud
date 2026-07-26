from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app import models, schemas


def get_task(db: Session, task_id: int) -> Optional[models.Task]:
    """Retrieve a single task by ID."""
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def get_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> List[models.Task]:
    """Query tasks with searching, filtering, pagination, and sorting."""
    query = db.query(models.Task)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                models.Task.title.ilike(search_pattern),
                models.Task.description.ilike(search_pattern),
                models.Task.category.ilike(search_pattern)
            )
        )

    if category and category != "all":
        query = query.filter(models.Task.category == category)

    if status and status != "all":
        query = query.filter(models.Task.status == status)

    if priority and priority != "all":
        query = query.filter(models.Task.priority == priority)

    # Sorting
    column = getattr(models.Task, sort_by, models.Task.created_at)
    if sort_order.lower() == "asc":
        query = query.order_by(column.asc())
    else:
        query = query.order_by(column.desc())

    return query.offset(skip).limit(limit).all()


def create_task(db: Session, task: schemas.TaskCreate) -> models.Task:
    """Create a new task record."""
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def update_task(db: Session, task_id: int, task_data: schemas.TaskUpdate) -> Optional[models.Task]:
    """Update existing task fields."""
    db_task = get_task(db, task_id)
    if not db_task:
        return None

    update_dict = task_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(db_task, key, value)

    db_task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int) -> bool:
    """Delete a task by ID."""
    db_task = get_task(db, task_id)
    if not db_task:
        return False

    db.delete(db_task)
    db.commit()
    return True


def get_task_stats(db: Session) -> schemas.TaskStats:
    """Calculate summary statistics for dashboard counters."""
    total = db.query(models.Task).count()
    completed = db.query(models.Task).filter(models.Task.status == "completed").count()
    in_progress = db.query(models.Task).filter(models.Task.status == "in_progress").count()
    pending = db.query(models.Task).filter(models.Task.status == "pending").count()
    high_priority = db.query(models.Task).filter(
        models.Task.priority.in_(["high", "critical"])
    ).count()

    return schemas.TaskStats(
        total=total,
        completed=completed,
        in_progress=in_progress,
        pending=pending,
        high_priority=high_priority
    )
