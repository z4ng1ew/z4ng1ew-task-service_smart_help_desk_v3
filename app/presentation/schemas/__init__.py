# app/presentation/schemas/__init__.py
"""
Pydantic schemas for the Task Management API.
This package organizes schemas by their functional purpose.
"""

# Импортируем все схемы для удобства использования из других модулей
# Например: from ..presentation.schemas import TaskCreate, TaskResponse

# task_schemas.py
from .task_schemas import TaskCreate, TaskUpdate, TaskResponse

# action_schemas.py
from .action_schemas import StatusChangeRequest, AssignTaskRequest, TaskRatingRequest, CompleteTaskRequest, RejectTaskRequest

# filter_schemas.py
from .filter_schemas import TaskFilterRequest

# history_schemas.py
from .history_schemas import TaskHistoryResponse, TaskHistoryListResponse

# statistics_schemas.py
from .statistics_schemas import TaskStatisticsResponse

# list_schemas.py
from .list_schemas import TaskListResponse

# Делаем их доступными при импорте из пакета
__all__ = [
    'TaskCreate', 'TaskUpdate', 'TaskResponse',
    'StatusChangeRequest', 'AssignTaskRequest', 'TaskRatingRequest', 'CompleteTaskRequest', 'RejectTaskRequest',
    'TaskFilterRequest',
    'TaskHistoryResponse', 'TaskHistoryListResponse',
    'TaskStatisticsResponse',
    'TaskListResponse',
]