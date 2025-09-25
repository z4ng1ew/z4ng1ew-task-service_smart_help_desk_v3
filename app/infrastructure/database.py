# app/infrastructure/database.py
# Импортируем из новых файлов
from ..core.database import db as core_db
# Обратите внимание на изменение путей импорта
from .task_repository import MongoTaskRepository
from .history_repository import MongoTaskHistoryRepository
from ..domain.repositories import TaskRepository, TaskHistoryRepository

class Database:
    def __init__(self):
        self.db = core_db

    def get_task_repository(self) -> TaskRepository:
        """Получение репозитория заявок"""
        return MongoTaskRepository(self.db.get_db())

    def get_history_repository(self) -> TaskHistoryRepository:
        """Получение репозитория истории"""
        return MongoTaskHistoryRepository(self.db.get_db())
async def create_indexes_on_startup(core_db_instance):
    """
    Создание индексов для оптимизации производительности.
    Вызывается при запуске приложения.
    """
    db = core_db_instance.get_db()
    # ... (вся логика создания индексов как в предыдущем main.py/create_indexes) ...
    print("Indexes created inside infrastructure module")


    
# Конец файла database.py