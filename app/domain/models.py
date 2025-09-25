# app/domain/models.py
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class TaskStatus(str, Enum):
    NEW = "new"
    ASSIGNED = "assigned" 
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CLOSED = "closed"
    REJECTED = "rejected"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium" 
    HIGH = "high"
    CRITICAL = "critical"

class TaskCategory(str, Enum):
    ELECTRICAL = "electrical"
    PLUMBING = "plumbing"
    REPAIR = "repair"
    STATIONERY = "stationery"
    CLEANING = "cleaning"
    OTHER = "other"

class Task(BaseModel):
    id: Optional[str] = None
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    category: TaskCategory
    location_id: str = Field(..., min_length=1)
    location_path: Optional[str] = None  # Полный путь помещения для удобства
    status: TaskStatus = TaskStatus.NEW
    priority: TaskPriority = TaskPriority.MEDIUM
    
    # Пользователи
    created_by: str = Field(..., min_length=1)
    assigned_to: Optional[str] = None
    
    # Временные метки
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    assigned_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    due_date: Optional[datetime] = None
    
    # Вложения и оценка
    attachments: List[str] = Field(default_factory=list)
    rating: Optional[int] = Field(None, ge=1, le=5)
    rating_comment: Optional[str] = Field(None, max_length=500)
    rated_at: Optional[datetime] = None
    rated_by: Optional[str] = None
    
    # Дополнительные поля
    tags: List[str] = Field(default_factory=list)
    estimated_hours: Optional[float] = Field(None, ge=0)
    actual_hours: Optional[float] = Field(None, ge=0)
    
    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v):
        """Проверка корректности рейтинга."""
        if v is not None and (v < 1 or v > 5):
            raise ValueError('Rating must be between 1 and 5')
        return v

    @model_validator(mode='before')
    @classmethod
    def set_updated_at(cls, data):
        """Устанавливает updated_at в текущее время перед валидацией."""
        # Этот валидатор вызывается перед созданием модели
        # и обновляет поле updated_at каждый раз при создании/обновлении объекта Pydantic
        data['updated_at'] = datetime.now()
        return data

    class Config:
        # Использовать значения Enum напрямую (например, "new" вместо TaskStatus.NEW)
        use_enum_values = True
        # Кастомные JSON энкодеры для типов
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
        # Дополнительные данные JSON-схемы (Pydantic V2 использует json_schema_extra)
        json_schema_extra = {
            "example": {
                "title": "Не работает розетка в аудитории",
                "description": "Розетка у доски не работает, нужен электрик",
                "category": "electrical",
                "location_id": "room_205",
                "priority": "high",
                "created_by": "user_123"
            }
        }

class TaskHistory(BaseModel):
    id: Optional[str] = None
    task_id: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1)  # created, status_changed, assigned, etc.
    field: Optional[str] = None  # какое поле изменилось
    old_value: Optional[Any] = None
    new_value: Optional[Any] = None
    changed_by: str = Field(..., min_length=1)
    changed_at: datetime = Field(default_factory=datetime.now)
    comment: Optional[str] = Field(None, max_length=500)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
        json_schema_extra = {
            "example": {
                "task_id": "T-2024-00123",
                "action": "status_changed",
                "field": "status", 
                "old_value": "new",
                "new_value": "in_progress",
                "changed_by": "user_456",
                "comment": "Начал работу над заявкой"
            }
        }

# Валидные переходы статусов
STATUS_TRANSITIONS = {
    TaskStatus.NEW: [TaskStatus.ASSIGNED, TaskStatus.REJECTED],
    TaskStatus.ASSIGNED: [TaskStatus.IN_PROGRESS, TaskStatus.REJECTED],
    TaskStatus.IN_PROGRESS: [TaskStatus.COMPLETED, TaskStatus.REJECTED],
    TaskStatus.COMPLETED: [TaskStatus.CLOSED, TaskStatus.IN_PROGRESS],  # можно вернуть в работу
    TaskStatus.CLOSED: [],  # финальный статус
    TaskStatus.REJECTED: [TaskStatus.NEW]  # можно переоткрыть
}

def is_valid_status_transition(from_status: TaskStatus, to_status: TaskStatus) -> bool:
    """Проверка валидности перехода статуса"""
    return to_status in STATUS_TRANSITIONS.get(from_status, [])
