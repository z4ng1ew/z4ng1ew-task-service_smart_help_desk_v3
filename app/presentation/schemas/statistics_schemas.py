# app/presentation/schemas/statistics_schemas.py
from pydantic import BaseModel
from typing import Optional

class TaskStatisticsResponse(BaseModel):
    total_tasks: int
    new_tasks: int
    assigned_tasks: int
    in_progress_tasks: int
    completed_tasks: int
    closed_tasks: int
    rejected_tasks: int
    avg_rating: Optional[float] = None
    total_rated: int

    class Config:
        json_schema_extra = {
            "example": {
                "total_tasks": 150,
                "new_tasks": 5,
                "assigned_tasks": 12,
                "in_progress_tasks": 8,
                "completed_tasks": 3,
                "closed_tasks": 120,
                "rejected_tasks": 2,
                "avg_rating": 4.2,
                "total_rated": 95
            }
        }