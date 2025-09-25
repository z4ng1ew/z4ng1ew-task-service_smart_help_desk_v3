# app/presentation/schemas/filter_schemas.py
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from ...domain.models import TaskStatus, TaskPriority, TaskCategory

class TaskFilterRequest(BaseModel):
    status: Optional[List[TaskStatus]] = None
    category: Optional[List[TaskCategory]] = None
    priority: Optional[List[TaskPriority]] = None
    created_by: Optional[str] = None
    assigned_to: Optional[str] = None
    location_id: Optional[str] = None
    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None
    search_text: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = None
    rating_min: Optional[int] = Field(None, ge=1, le=5)
    rating_max: Optional[int] = Field(None, ge=1, le=5)
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)
    sort_by: str = Field("created_at", pattern="^(created_at|updated_at|priority|status|due_date)$")
    sort_order: str = Field("desc", pattern="^(asc|desc)$")

    @field_validator('rating_min', 'rating_max')
    @classmethod
    def validate_rating(cls, v):
        if v is not None and (v < 1 or v > 5):
            raise ValueError('Rating must be between 1 and 5')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "status": ["new", "assigned"],
                "category": ["electrical"],
                "priority": ["high", "critical"],
                "search_text": "розетка",
                "limit": 20,
                "offset": 0,
                "sort_by": "created_at",
                "sort_order": "desc"
            }
        }