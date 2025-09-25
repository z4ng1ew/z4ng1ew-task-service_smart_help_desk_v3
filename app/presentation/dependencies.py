# app/presentation/dependencies.py
from fastapi import Depends, HTTPException, status
# ИСПРАВЛЕНО: Правильные относительные импорты
from ..domain.services import TaskService
from ..infrastructure.database import Database

def get_database() -> Database:
    """Получение экземпляра базы данных"""
    return Database()

def get_task_service(db: Database = Depends(get_database)) -> TaskService:
    """Получение сервиса для работы с заявками"""
    task_repository = db.get_task_repository()
    history_repository = db.get_history_repository()
    return TaskService(task_repository, history_repository)
