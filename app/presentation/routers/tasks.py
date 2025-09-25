# app/presentation/routers/tasks.py

# Импорты из стандартной библиотеки и FastAPI
from fastapi import APIRouter, HTTPException, status, Depends, Query, Path  # <-- ИСПРАВЛЕНО: добавлен status
from typing import List, Optional
import traceback

# Импорты из слоя домена (domain)
from ...domain.services import TaskService
from ...domain.repositories import TaskFilter
from ...domain.models import TaskStatus, TaskCategory, TaskPriority

# Импорты из слоя представления (presentation)
from ..dependencies import get_task_service
from ..schemas import (
    TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
)
from .common import get_current_user_id


# Убедимся, что TaskResponse поддерживает ORM-модели
# Если в schemas/task.py еще не добавлено — раскомментируй или добавь вручную:
# from pydantic import ConfigDict
# class TaskResponse(BaseModel):
#     ...
#     model_config = ConfigDict(from_attributes=True)


def include_routes(router: APIRouter):
    """Регистрирует endpoints в переданном роутере"""

    # --- Создание новой заявки (POST /) ---
    @router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
    async def create_task(
        task: TaskCreate,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Создание новой заявки (UC002)"""
        try:
            task_data_dict = task.dict()
            created_task = await service.create_task(task_data_dict, current_user)
            # Конвертируем в Pydantic-схему, если сервис возвращает ORM-объект
            if not isinstance(created_task, TaskResponse):
                created_task = TaskResponse.model_validate(created_task, from_attributes=True)
            return created_task
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            print(f"Unexpected error in create_task router: {e}")
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error"
            )

    # --- Получение списка заявок (GET /) ---
    @router.get("/", response_model=TaskListResponse)
    async def list_tasks(
        status_filter: Optional[List[TaskStatus]] = Query(None, alias="status"),
        category: Optional[List[TaskCategory]] = Query(None),
        priority: Optional[List[TaskPriority]] = Query(None),
        created_by: Optional[str] = Query(None),
        assigned_to: Optional[str] = Query(None),
        location_id: Optional[str] = Query(None),
        created_from: Optional[str] = Query(None),
        created_to: Optional[str] = Query(None),
        search_text: Optional[str] = Query(None),
        tags: Optional[List[str]] = Query(None),
        rating_min: Optional[int] = Query(None, ge=1, le=5),
        rating_max: Optional[int] = Query(None, ge=1, le=5),
        limit: int = Query(20, ge=1, le=100),
        offset: int = Query(0, ge=0),
        sort_by: str = Query("created_at"),
        sort_order: str = Query("desc"),
        
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение списка заявок с фильтрацией и пагинацией"""
        try:
            task_filter = TaskFilter(
                status=[s.value for s in status_filter] if status_filter else None,
                category=[cat.value for cat in category] if category else None,
                priority=[pri.value for pri in priority] if priority else None,
                created_by=created_by,
                assigned_to=assigned_to,
                location_id=location_id,
                created_from=created_from,
                created_to=created_to,
                search_text=search_text,
                tags=tags,
                rating_min=rating_min,
                rating_max=rating_max,
                limit=limit,
                offset=offset,
                sort_by=sort_by,
                sort_order=sort_order
            )
            
            tasks, total = await service.list_tasks(task_filter)
            
            # КОНВЕРТАЦИЯ: ORM Task → Pydantic TaskResponse
            task_responses = [
                TaskResponse.model_validate(task, from_attributes=True)
                for task in tasks
            ]
            
            return TaskListResponse(
                items=task_responses,
                total=total,
                limit=limit,
                offset=offset,
                has_next=offset + limit < total,
                has_prev=offset > 0
            )
            
        except Exception as e:
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,  # <-- Теперь status импортирован
                detail=f"Error listing tasks: {str(e)}"
            )

    # --- Получение заявки по ID (GET /{task_id}) ---
    @router.get("/{task_id}", response_model=TaskResponse)
    async def get_task(
        task_id: str = Path(..., description="ID или номер заявки"),
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение заявки по ID (UC003)"""
        try:
            task = await service.get_task(task_id)
            if not task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            # Конвертируем в Pydantic-схему
            if not isinstance(task, TaskResponse):
                task = TaskResponse.model_validate(task, from_attributes=True)
            return task
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except HTTPException:
            raise
        except Exception as e:
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error"
            )

    # --- Обновление заявки (PUT /{task_id}) ---
    @router.put("/{task_id}", response_model=TaskResponse)
    async def update_task(
        task_id: str = Path(..., description="ID или номер заявки"),
        task_update: TaskUpdate = ...,
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Обновление заявки"""
        try:
            existing_task = await service.get_task(task_id)
            if not existing_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            # Обновляем только переданные поля
            update_data = task_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(existing_task, field, value)
            
            updated_task = await service.update_task(task_id, existing_task, current_user)
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            # Конвертируем в Pydantic-схему
            if not isinstance(updated_task, TaskResponse):
                updated_task = TaskResponse.model_validate(updated_task, from_attributes=True)
            return updated_task
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error updating task: {str(e)}"
            )

    # --- Удаление заявки (DELETE /{task_id}) ---
    @router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def delete_task(
        task_id: str = Path(..., description="ID или номер заявки"),
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Удаление заявки"""
        try:
            deleted = await service.delete_task(task_id, current_user)
            if not deleted:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            return None  # 204 No Content
            
        except Exception as e:
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error deleting task: {str(e)}"
            )

    # --- Получение "моих" заявок (GET /my/tasks) ---
    @router.get("/my/tasks", response_model=List[TaskResponse])
    async def get_my_tasks(
        include_created: bool = Query(True, description="Включить созданные мной заявки"),
        include_assigned: bool = Query(True, description="Включить назначенные на меня заявки"),
        limit: int = Query(20, ge=1, le=100),
        
        service: TaskService = Depends(get_task_service),
        current_user: str = Depends(get_current_user_id)
    ):
        """Получение моих заявок (созданные мной или назначенные на меня) (UC003)"""
        try:
            tasks = await service.get_my_tasks(
                current_user, 
                include_created, 
                include_assigned, 
                limit
            )
            # Конвертируем в Pydantic-схемы
            task_responses = [
                TaskResponse.model_validate(task, from_attributes=True)
                for task in tasks
            ]
            return task_responses
            
        except Exception as e:
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error getting my tasks: {str(e)}"
            )