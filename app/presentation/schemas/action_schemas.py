# app/presentation/schemas/action_schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from ...domain.models import TaskStatus

class StatusChangeRequest(BaseModel):
    status: TaskStatus
    comment: Optional[str] = Field(None, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "in_progress",
                "comment": "Начинаю работу над заявкой"
            }
        }

class AssignTaskRequest(BaseModel):
    assigned_to: str = Field(..., min_length=1)
    comment: Optional[str] = Field(None, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "assigned_to": "executor_456",
                "comment": "Назначаю электрика Петрова И.И."
            }
        }

class TaskRatingRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "rating": 5,
                "comment": "Отличная работа, все сделано быстро и качественно"
            }
        }

class CompleteTaskRequest(BaseModel):
    comment: Optional[str] = Field(None, max_length=500)
    actual_hours: Optional[float] = Field(None, ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "comment": "Розетка отремонтирована, все работает",
                "actual_hours": 1.5
            }
        }

class RejectTaskRequest(BaseModel):
    comment: str = Field(..., min_length=1, max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "comment": "Невозможно выполнить - нет необходимых материалов"
            }
        }