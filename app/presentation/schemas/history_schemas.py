# app/presentation/schemas/history_schemas.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TaskHistoryResponse(BaseModel):
    id: str
    task_id: str
    action: str
    field: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    changed_by: str
    changed_at: datetime
    comment: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        json_schema_extra = {
            "example": {
                "id": "hist_123",
                "task_id": "T-2024-00123",
                "action": "status_changed",
                "field": "status",
                "old_value": "new",
                "new_value": "assigned",
                "changed_by": "dispatcher_001",
                "changed_at": "2024-01-18T11:00:00",
                "comment": "Назначена электрику Петрову И.И."
            }
        }

class TaskHistoryListResponse(BaseModel):
    items: List[TaskHistoryResponse]
    total: int
    limit: int
    offset: int