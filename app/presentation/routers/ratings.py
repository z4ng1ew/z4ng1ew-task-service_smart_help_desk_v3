# app/presentation/routers/ratings.py
from fastapi import APIRouter, HTTPException, status, Depends
# Импорт TaskService для аннотаций
from ...domain.services import TaskService
# Импортируем схемы из нового пакета
from ..schemas import TaskRatingRequest, TaskResponse
from ..dependencies import get_task_service
# Импорт вспомогательной функции из common
from .common import get_current_user_id
# ------------------

def include_routes(router: APIRouter):
    """Регистрирует endpoints для оценки в переданном роутере"""

    @router.post("/{task_id}/rating", response_model=TaskResponse)
    async def rate_task(
        task_id: str,
        rating_request: TaskRatingRequest,
        service: TaskService = Depends(get_task_service),
        # Используем импортированную функцию
        current_user: str = Depends(get_current_user_id)
    ):
        """Оценить выполненную заявку (доступно заявителю и руководству) (UC032)"""
        try:
            updated_task = await service.rate_task(
                task_id,
                rating_request.rating,
                rating_request.comment,
                current_user
            )
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error rating task: {str(e)}"
            )