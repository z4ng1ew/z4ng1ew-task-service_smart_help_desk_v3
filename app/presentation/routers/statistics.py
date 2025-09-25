# app/presentation/routers/statistics.py
from fastapi import APIRouter, HTTPException, status, Depends, Query
# Добавлены недостающие импорты
from typing import Optional
# Импорт TaskService для аннотаций
from ...domain.services import TaskService
# Импортируем схемы из нового пакета
from ..schemas import TaskStatisticsResponse
from ..dependencies import get_task_service
# Импорт вспомогательной функции из common
from .common import get_current_user_id
# ------------------

def include_routes(router: APIRouter):
    """Регистрирует endpoints для статистики в переданном роутере"""

    @router.get("/statistics", response_model=TaskStatisticsResponse)
    async def get_statistics(
        date_from: Optional[str] = Query(None, description="Дата от (ISO format)"),
        date_to: Optional[str] = Query(None, description="Дата до (ISO format)"),
        service: TaskService = Depends(get_task_service),
        # Используем импортированную функцию
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение статистики по заявкам (UC028)"""
        try:
            filters = {}
            if date_from:
                filters["date_from"] = date_from
            if date_to:
                filters["date_to"] = date_to
            
            stats = await service.get_statistics(filters)
            return TaskStatisticsResponse(**stats)
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error getting statistics: {str(e)}"
            )
