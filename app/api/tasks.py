from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get("/stats", response_model=schemas.TaskStats)
def read_task_stats(db: Session = Depends(get_db)):
    """Retrieve summary dashboard metrics (Total, Completed, In-Progress, Pending, High Priority)."""
    return crud.get_task_stats(db)


@router.get("/", response_model=List[schemas.TaskResponse])
def read_tasks(
    skip: int = Query(0, ge=0, description="Offset for pagination"),
    limit: int = Query(100, ge=1, le=500, description="Max results limit"),
    search: Optional[str] = Query(None, description="Search keyword in title or description"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    status: Optional[str] = Query(None, description="Filter by status (pending, in_progress, completed)"),
    priority: Optional[str] = Query(None, description="Filter by priority (low, medium, high, critical)"),
    sort_by: str = Query("created_at", description="Sort field (created_at, due_date, priority, title)"),
    sort_order: str = Query("desc", description="Sort order (asc or desc)"),
    db: Session = Depends(get_db)
):
    """Retrieve tasks list with optional searching, filtering, sorting, and pagination."""
    return crud.get_tasks(
        db,
        skip=skip,
        limit=limit,
        search=search,
        category=category,
        status=status,
        priority=priority,
        sort_by=sort_by,
        sort_order=sort_order
    )


@router.get("/{task_id}", response_model=schemas.TaskResponse)
def read_task(task_id: int, db: Session = Depends(get_db)):
    """Retrieve details for a specific task by ID."""
    db_task = crud.get_task(db, task_id=task_id)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    return db_task


@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_new_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    """Create a new task."""
    return crud.create_task(db=db, task=task)


@router.put("/{task_id}", response_model=schemas.TaskResponse)
def update_task_details(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db)):
    """Update task fields (full or partial)."""
    db_task = crud.update_task(db=db, task_id=task_id, task_data=task)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    return db_task


@router.patch("/{task_id}", response_model=schemas.TaskResponse)
def patch_task_details(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db)):
    """Partially update specific task fields."""
    db_task = crud.update_task(db=db, task_id=task_id, task_data=task)
    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    return db_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task by ID."""
    success = crud.delete_task(db=db, task_id=task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    return None
