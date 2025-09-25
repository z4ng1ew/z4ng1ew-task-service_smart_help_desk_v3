# app/presentation/schemas/task_schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from ...domain.models import TaskStatus, TaskPriority, TaskCategory

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    category: TaskCategory
    location_id: str = Field(..., min_length=1)
    location_path: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    tags: List[str] = Field(default_factory=list)
    estimated_hours: Optional[float] = Field(None, ge=0)
    attachments: List[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Не работает розетка в аудитории 205",
                "description": "Розетка у доски не работает, нужен электрик",
                "category": "electrical",
                "location_id": "room_205",
                "location_path": "Главный корпус / 2 этаж / Аудитория 205",
                "priority": "high",
                "tags": ["срочно", "электрика"],
                "estimated_hours": 1.0,
                "attachments": ["file_123"]
            }
        }

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    category: Optional[TaskCategory] = None
    location_id: Optional[str] = None
    location_path: Optional[str] = None
    priority: Optional[TaskPriority] = None
    tags: Optional[List[str]] = None
    estimated_hours: Optional[float] = Field(None, ge=0)
    actual_hours: Optional[float] = Field(None, ge=0)
    attachments: Optional[List[str]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Обновленное название заявки",
                "description": "Обновленное описание",
                "priority": "medium",
                "actual_hours": 1.5
            }
        }

class TaskResponse(BaseModel):
    id: str
    task_number: Optional[str] = None
    title: str
    description: Optional[str] = None
    category: TaskCategory
    location_id: str
    location_path: Optional[str] = None
    status: TaskStatus
    priority: TaskPriority
    created_by: str
    assigned_to: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    assigned_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    due_date: Optional[datetime] = None
    attachments: List[str] = []
    rating: Optional[int] = None
    rating_comment: Optional[str] = None
    rated_at: Optional[datetime] = None
    rated_by: Optional[str] = None
    tags: List[str] = []
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "task_number": "T-2024-00123",
                "title": "Не работает розетка в аудитории 205",
                "description": "Розетка у доски не работает",
                "category": "electrical",
                "location_id": "room_205",
                "location_path": "Главный корпус / 2 этаж / Аудитория 205",
                "status": "new",
                "priority": "high",
                "created_by": "user_123",
                "assigned_to": None,
                "created_at": "2024-01-18T10:30:00",
                "updated_at": "2024-01-18T10:30:00"
            }
        }