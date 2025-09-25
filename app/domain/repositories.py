from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from .models import Task, TaskHistory, TaskStatus

class TaskFilter:
    """Класс для фильтрации заявок"""
    def __init__(
        self,
        status: Optional[List[TaskStatus]] = None,
        category: Optional[List[str]] = None, 
        priority: Optional[List[str]] = None,
        created_by: Optional[str] = None,
        assigned_to: Optional[str] = None,
        location_id: Optional[str] = None,
        created_from: Optional[str] = None,  # ISO datetime string
        created_to: Optional[str] = None,    # ISO datetime string
        search_text: Optional[str] = None,   # поиск в title/description
        tags: Optional[List[str]] = None,
        rating_min: Optional[int] = None,
        rating_max: Optional[int] = None,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc"  # asc/desc
    ):
        self.status = status or []
        self.category = category or []
        self.priority = priority or []
        self.created_by = created_by
        self.assigned_to = assigned_to
        self.location_id = location_id
        self.created_from = created_from
        self.created_to = created_to
        self.search_text = search_text
        self.tags = tags or []
        self.rating_min = rating_min
        self.rating_max = rating_max
        self.limit = max(1, min(limit, 100))  # ограничиваем от 1 до 100
        self.offset = max(0, offset)
        self.sort_by = sort_by
        self.sort_order = sort_order

class TaskRepository(ABC):
    @abstractmethod
    async def create_task(self, task: Task) -> Task:
        """Создание новой заявки"""
        pass

    @abstractmethod
    async def get_task(self, task_id: str) -> Optional[Task]:
        """Получение заявки по ID"""
        pass

    @abstractmethod
    async def update_task(self, task_id: str, task: Task) -> Optional[Task]:
        """Обновление заявки"""
        pass

    @abstractmethod
    async def delete_task(self, task_id: str) -> bool:
        """Удаление заявки"""
        pass

    @abstractmethod
    async def list_tasks(self, task_filter: TaskFilter) -> tuple[List[Task], int]:
        """Получение списка заявок с фильтрацией и общим количеством"""
        pass
    
    @abstractmethod
    async def change_status(self, task_id: str, new_status: TaskStatus, changed_by: str, comment: Optional[str] = None) -> Optional[Task]:
        """Изменение статуса заявки с проверкой валидности перехода"""
        pass
    
    @abstractmethod
    async def assign_task(self, task_id: str, assigned_to: str, assigned_by: str, comment: Optional[str] = None) -> Optional[Task]:
        """Назначение исполнителя"""
        pass
    
    @abstractmethod
    async def rate_task(self, task_id: str, rating: int, comment: Optional[str], rated_by: str) -> Optional[Task]:
        """Оценка выполненной заявки"""
        pass
    
    @abstractmethod
    async def get_task_statistics(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Получение статистики по заявкам"""
        pass

class TaskHistoryRepository(ABC):
    @abstractmethod
    async def create_history_record(self, history: TaskHistory) -> TaskHistory:
        """Создание записи в истории"""
        pass
    
    @abstractmethod
    async def get_task_history(self, task_id: str, limit: int = 50, offset: int = 0) -> tuple[List[TaskHistory], int]:
        """Получение истории изменений заявки"""
        pass
    
    @abstractmethod
    async def get_user_history(self, user_id: str, limit: int = 50, offset: int = 0) -> tuple[List[TaskHistory], int]:
        """Получение истории действий пользователя"""
        pass