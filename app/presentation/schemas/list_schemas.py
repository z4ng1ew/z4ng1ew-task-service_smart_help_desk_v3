# app/presentation/schemas/list_schemas.py
from pydantic import BaseModel, model_validator
from typing import List
from .task_schemas import TaskResponse # Импортируем TaskResponse из соседнего файла

class TaskListResponse(BaseModel):
    items: List[TaskResponse]
    total: int
    limit: int
    offset: int
    has_next: bool
    has_prev: bool

    @model_validator(mode='after')
    def calculate_flags(self):
        if hasattr(self, 'total') and hasattr(self, 'limit') and hasattr(self, 'offset'):
            self.has_next = self.offset + self.limit < self.total
        else:
            self.has_next = False

        if hasattr(self, 'offset'):
            self.has_prev = self.offset > 0
        else:
            self.has_prev = False
        return self