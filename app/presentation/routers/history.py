# app/presentation/routers/history.py
from fastapi import APIRouter, HTTPException, status, Depends, Query
# Импорт TaskService для аннотаций
from ...domain.services import TaskService
# Импортируем схемы из нового пакета
from ..schemas import TaskHistoryListResponse
# Импортируем функцию зависимости для TaskService
from ..dependencies import get_task_service
# Импорт вспомогательной функции для получения ID пользователя
from .common import get_current_user_id

def include_routes(router: APIRouter):
    """Регистрирует endpoints для истории в переданном роутере"""

    @router.get("/{task_id}/history", response_model=TaskHistoryListResponse)
    async def get_task_history(
        task_id: str,
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0),
        # ИСПРАВЛЕНО: Зависимость от TaskService через get_task_service
        service: TaskService = Depends(get_task_service),
        # Используем импортированную функцию для получения текущего пользователя
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение истории изменений заявки (UC017)"""
        try:
            # Проверяем существование заявки
            task = await service.get_task(task_id)
            if not task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            # TODO: проверка прав доступа к истории
            
            history_records, total = await service.get_task_history(task_id, limit, offset)
            
            return TaskHistoryListResponse(
                items=history_records,
                total=total,
                limit=limit,
                offset=offset
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error getting task history: {str(e)}"
            )

    @router.get("/history/user/{user_id}", response_model=TaskHistoryListResponse)
    async def get_user_history(
        user_id: str,
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0),
        # ИСПРАВЛЕНО: Зависимость от TaskService через get_task_service
        service: TaskService = Depends(get_task_service),
        # Используем импортированную функцию для получения текущего пользователя
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение истории действий пользователя (UC017)"""
        try:
            # TODO: проверка прав (только администраторы или сам пользователь)
            
            history_records, total = await service.get_user_history(user_id, limit, offset)
            
            return TaskHistoryListResponse(
                items=history_records,
                total=total,
                limit=limit,
                offset=offset
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error getting user history: {str(e)}"
            )
