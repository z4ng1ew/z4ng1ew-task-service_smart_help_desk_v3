# app/presentation/routers/status_actions.py
from fastapi import APIRouter, HTTPException, status, Depends, Query
# Добавлены недостающие импорты
from typing import Optional
import traceback # <-- ДОБАВИТЬ для логирования ошибок
# Импорт TaskService для аннотаций
from ...domain.services import TaskService
from ..dependencies import get_task_service
# Импортируем схемы из нового пакета
from ..schemas import (
    StatusChangeRequest, AssignTaskRequest, CompleteTaskRequest, RejectTaskRequest, TaskResponse
)
# Импорт вспомогательной функции из common
from .common import get_current_user_id
# ------------------

def include_routes(router: APIRouter):
    """Регистрирует endpoints для работы со статусами в переданном роутере"""

    @router.patch("/{task_id}/status", response_model=TaskResponse)
    async def change_status(
        task_id: str,
        status_request: StatusChangeRequest,
        service: TaskService = Depends(get_task_service),
        # Используем импортированную функцию
        current_user: str = Depends(get_current_user_id)
    ):
        """Изменение статуса заявки"""
        # ... (логика функции без изменений) ...
        # Везде внутри этой функции и других функций в этом файле
        # current_user: str = Depends(get_current_user_id) остается таким же.
        # Меняется только *откуда* берется get_current_user_id - из common.py вместо __init__.py.
        try:
            updated_task = await service.change_status(
                task_id,
                status_request.status,
                current_user,
                status_request.comment
            )
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router change_status): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router change_status): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error changing status: {str(e)}"
            )

    @router.patch("/{task_id}/assign", response_model=TaskResponse)
    async def assign_task(
        task_id: str,
        assign_request: AssignTaskRequest,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Назначение исполнителя заявки (UC008)"""
        try:
            updated_task = await service.assign_task(
                task_id,
                assign_request.assigned_to,
                current_user,
                assign_request.comment
            )
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router assign_task): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router assign_task): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error assigning task: {str(e)}"
            )

    @router.post("/{task_id}/start", response_model=TaskResponse)
    async def start_task(
        task_id: str,
        comment: Optional[str] = None,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Начать работу над заявкой (перевести в статус 'в работе') (UC008)"""
        try:
            print(f"DEBUG (Router start_task): Start processing request for task_id={task_id}")
            updated_task = await service.start_task(task_id, current_user, comment)
            print(f"DEBUG (Router start_task): service.start_task returned: {updated_task} (type: {type(updated_task)})")
            
            if not updated_task:
                print(f"DEBUG (Router start_task): Task is None, raising 404 HTTPException")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            print(f"DEBUG (Router start_task): Task found, returning it.")
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router start_task): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router start_task): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error starting task: {str(e)}"
            )

    @router.post("/{task_id}/complete", response_model=TaskResponse)
    async def complete_task(
        task_id: str,
        complete_request: CompleteTaskRequest,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Завершить работу над заявкой (UC008)"""
        try:
            updated_task = await service.complete_task(
                task_id,
                current_user,
                complete_request.actual_hours,
                complete_request.comment
            )
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router complete_task): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router complete_task): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error completing task: {str(e)}"
            )

    @router.post("/{task_id}/close", response_model=TaskResponse)
    async def close_task(
        task_id: str,
        comment: Optional[str] = None,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Закрыть заявку (финальное подтверждение)"""
        try:
            updated_task = await service.close_task(task_id, current_user, comment)
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router close_task): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router close_task): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error closing task: {str(e)}"
            )

    @router.post("/{task_id}/reject", response_model=TaskResponse)
    async def reject_task(
        task_id: str,
        reject_request: RejectTaskRequest,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Отклонить заявку с обязательным указанием причины"""
        try:
            updated_task = await service.reject_task(
                task_id,
                current_user,
                reject_request.comment
            )
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            return updated_task
            
        except ValueError as e:
            # Логируем ValueError для отладки
            print(f"DEBUG (Router reject_task): Caught ValueError: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            # Логируем все остальные ошибки
            print(f"ERROR (Router reject_task): Unexpected error: {type(e).__name__}: {e}")
            traceback.print_exc() # <-- ДОБАВИТЬ
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error rejecting task: {str(e)}"
            )
