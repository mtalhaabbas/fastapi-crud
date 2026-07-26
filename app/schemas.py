from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

PriorityType = Literal["low", "medium", "high", "critical"]
StatusType = Literal["pending", "in_progress", "completed"]


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, json_schema_extra={"example": "Design Homepage UI"})
    description: Optional[str] = Field(None, json_schema_extra={"example": "Build modern glassmorphism UI components"})
    category: str = Field(default="General", max_length=100, json_schema_extra={"example": "Design"})
    priority: PriorityType = Field(default="medium", json_schema_extra={"example": "high"})
    status: StatusType = Field(default="pending", json_schema_extra={"example": "in_progress"})
    due_date: Optional[str] = Field(None, json_schema_extra={"example": "2026-08-15"})


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    priority: Optional[PriorityType] = None
    status: Optional[StatusType] = None
    due_date: Optional[str] = None


class TaskResponse(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskStats(BaseModel):
    total: int
    completed: int
    in_progress: int
    pending: int
    high_priority: int
