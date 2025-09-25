# app/infrastructure/history_repository.py
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..domain.repositories import TaskHistoryRepository
from ..domain.models import TaskHistory
from typing import List, Optional, Tuple
from bson import ObjectId
from datetime import datetime
import pymongo

class MongoTaskHistoryRepository(TaskHistoryRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.task_history
    
    async def create_history_record(self, history: TaskHistory) -> TaskHistory:
        """Создание записи в истории"""
        try:
            history_dict = history.dict(exclude={"id"})
            result = await self.collection.insert_one(history_dict)
            history.id = str(result.inserted_id)
            return history
        except Exception as e:
            print(f"Error in create_history_record: {e}")
            return history
    
    async def get_task_history(self, task_id: str, limit: int = 50, offset: int = 0) -> tuple[List[TaskHistory], int]:
        """Получение истории изменений заявки"""
        try:
            filter_doc = {"task_id": task_id}
            
            # Общее количество
            total_count = await self.collection.count_documents(filter_doc)
            
            # Получаем записи с пагинацией, сортируем по времени (новые первые)
            cursor = self.collection.find(filter_doc).sort(
                "changed_at", pymongo.DESCENDING
            ).skip(offset).limit(limit)
            
            history_records = []
            async for record in cursor:
                record["id"] = str(record.pop("_id"))
                history_records.append(TaskHistory(**record))
            
            return history_records, total_count
            
        except Exception as e:
            print(f"Error in get_task_history: {e}")
            return [], 0
    
    async def get_user_history(self, user_id: str, limit: int = 50, offset: int = 0) -> tuple[List[TaskHistory], int]:
        """Получение истории действий пользователя"""
        try:
            filter_doc = {"changed_by": user_id}
            
            # Общее количество
            total_count = await self.collection.count_documents(filter_doc)
            
            # Получаем записи с пагинацией
            cursor = self.collection.find(filter_doc).sort(
                "changed_at", pymongo.DESCENDING
            ).skip(offset).limit(limit)
            
            history_records = []
            async for record in cursor:
                record["id"] = str(record.pop("_id"))
                history_records.append(TaskHistory(**record))
            
            return history_records, total_count
            
        except Exception as e:
            print(f"Error in get_user_history: {e}")
            return [], 0

# Конец файла history_repository.py