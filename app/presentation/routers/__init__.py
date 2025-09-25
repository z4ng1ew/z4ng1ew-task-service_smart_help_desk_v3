# app/presentation/routers/__init__.py
"""
Presentation layer for task management - Routers package.
This package collects all API routes. The `attach_to_app` function must be called
explicitly from main.py to register all routes with the FastAPI application.
"""
from fastapi import FastAPI

# --- Импортируем функции подключения роутеров из каждого модуля ---
# Эти импорты необходимы, чтобы функции include_routes были доступны
from . import tasks, status_actions, ratings, history, statistics

def attach_to_app(app: FastAPI):
    """
    Attaches all task-related API routes to the given FastAPI application instance.
    This function should be called once during application startup (e.g., in main.py).
    """
    print("DEBUG: Starting attach_to_app for task routers")
    
    # Импортируем APIRouter внутри функции, чтобы избежать циклических импортов на уровне модуля
    from fastapi import APIRouter
    
    # Создаем основной роутер для задач
    router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])

    # --- Подключаем endpoints из каждого модуля ---
    
    # 1. Основные CRUD и список задач
    tasks.include_routes(router)
    print("DEBUG: Tasks routes included")
    
    # 2. Действия со статусами (assign, start, complete, close, reject)
    status_actions.include_routes(router)
    print("DEBUG: Status actions routes included")
    
    # 3. Оценка выполненных задач
    ratings.include_routes(router)
    print("DEBUG: Ratings routes included")
    
    # 4. История изменений
    history.include_routes(router)
    print("DEBUG: History routes included")
    
    # 5. Статистика
    statistics.include_routes(router)
    print("DEBUG: Statistics routes included")

    # --- Регистрируем объединенный роутер в приложении ---
    app.include_router(router)
    print("DEBUG: Main task router attached to app")

    # --- Добавляем служебные endpoints напрямую в приложение ---
    # (Эти endpoints можно оставить тут или перенести в main.py, как было раньше.
    #  Оставим здесь для соответствия предыдущему подходу).
    
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "task-service"}

    @app.get("/")
    async def root():
        return {
            "service": "Task Service",
            "version": "1.0.0",
            "description": "Service for managing tasks and requests",
            "endpoints": {
                "tasks": "/api/v1/tasks",
                "health": "/health",
                "docs": "/docs"
            }
        }
    
    print("DEBUG: Utility endpoints (/health, /) attached to app")
    print("✅ All task routers successfully attached to the application.")

# --- ВСЁ. Больше ничего. ---
# Этот модуль не должен выполнять никаких действий при импорте.
# Он только предоставляет функцию `attach_to_app`.
