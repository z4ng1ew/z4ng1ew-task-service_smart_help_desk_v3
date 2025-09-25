# app/infrastructure/task_repository.py
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..domain.repositories import TaskRepository, TaskFilter
from ..domain.models import Task, TaskStatus
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime
import pymongo

class MongoTaskRepository(TaskRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.tasks
        self.db = db

    async def create_task(self, task: Task) -> Task:
        """Создание новой заявки"""
        task_dict = task.dict(exclude={"id"})
        
        # Генерируем уникальный номер заявки
        year = datetime.now().year
        counter_doc = await self.db.counters.find_one_and_update(
            {"_id": f"task_{year}"},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=pymongo.ReturnDocument.AFTER
        )
        
        task_number = f"T-{year}-{counter_doc['seq']:05d}"
        task_dict["task_number"] = task_number
        
        result = await self.collection.insert_one(task_dict)
        task.id = str(result.inserted_id)
        return task

    async def get_task(self, task_id: str) -> Optional[Task]:
        """Получение заявки по ID"""
        try:
            # Добавим отладочный принт
            print(f"DEBUG: Attempting to find task with ID: '{task_id}'")
        
            if not ObjectId.is_valid(task_id):
                print(f"DEBUG: '{task_id}' is not a valid ObjectId")
                # Возможно это номер заявки
                task_doc = await self.collection.find_one({"task_number": task_id})
            else:
                print(f"DEBUG: '{task_id}' is a valid ObjectId")
                task_doc = await self.collection.find_one({"_id": ObjectId(task_id)})
        
            if task_doc:
                task_doc["id"] = str(task_doc.pop("_id"))
                return Task(**task_doc)
            print(f"DEBUG: No task found for ID: '{task_id}'")
            return None
        except Exception as e:
            # Этот принт должен был уже сработать, если была ошибка
            print(f"Error in get_task: {e}")
            # Можно добавить traceback для более подробной информации
            import traceback
            traceback.print_exc()
            return None # Возвращаем None даже в случае ошибки, чтобы не ломать логику выше

    async def update_task(self, task_id: str, task: Task) -> Optional[Task]:
        """Обновление заявки"""
        try:
            if not ObjectId.is_valid(task_id):
                return None
            
            task_dict = task.dict(exclude={"id"})
            task_dict["updated_at"] = datetime.now()
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": task_dict}
            )
            
            if result.modified_count:
                return await self.get_task(task_id)
            return None
            
        except Exception as e:
            print(f"Error in update_task: {e}") # Исправлено сообщение об ошибке
            return None

    async def delete_task(self, task_id: str) -> bool:
        """Удаление заявки"""
        try:
            if not ObjectId.is_valid(task_id):
                return False
            
            result = await self.collection.delete_one({"_id": ObjectId(task_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error in delete_task: {e}")
            return False

    async def list_tasks(self, task_filter: TaskFilter) -> tuple[List[Task], int]:
        """Получение списка заявок с фильтрацией"""
        try:
            # Строим фильтр MongoDB
            mongo_filter = {}
            
            if task_filter.status:
                mongo_filter["status"] = {"$in": [s.value for s in task_filter.status]}
            
            if task_filter.category:
                mongo_filter["category"] = {"$in": task_filter.category}
            
            if task_filter.priority:
                mongo_filter["priority"] = {"$in": task_filter.priority}
            
            if task_filter.created_by:
                mongo_filter["created_by"] = task_filter.created_by
            
            if task_filter.assigned_to:
                mongo_filter["assigned_to"] = task_filter.assigned_to
            
            if task_filter.location_id:
                mongo_filter["location_id"] = task_filter.location_id
            
            # Фильтр по времени создания
            if task_filter.created_from or task_filter.created_to:
                date_filter = {}
                if task_filter.created_from:
                    # Предполагаем, что даты приходят в ISO формате, возможно с 'Z'
                    date_filter["$gte"] = datetime.fromisoformat(task_filter.created_from.replace('Z', '+00:00'))
                if task_filter.created_to:
                    date_filter["$lte"] = datetime.fromisoformat(task_filter.created_to.replace('Z', '+00:00'))
                if date_filter: # Добавляем фильтр только если он не пустой
                    mongo_filter["created_at"] = date_filter
            
            # Текстовый поиск
            if task_filter.search_text:
                mongo_filter["$or"] = [
                    {"title": {"$regex": task_filter.search_text, "$options": "i"}},
                    {"description": {"$regex": task_filter.search_text, "$options": "i"}},
                    {"task_number": {"$regex": task_filter.search_text, "$options": "i"}}
                ]
            
            # Фильтр по тегам
            if task_filter.tags:
                mongo_filter["tags"] = {"$in": task_filter.tags}
            
            # Фильтр по рейтингу
            if task_filter.rating_min is not None or task_filter.rating_max is not None:
                rating_filter = {}
                if task_filter.rating_min is not None:
                    rating_filter["$gte"] = task_filter.rating_min
                if task_filter.rating_max is not None:
                    rating_filter["$lte"] = task_filter.rating_max
                mongo_filter["rating"] = rating_filter
            
            # Получаем общее количество
            total_count = await self.collection.count_documents(mongo_filter)
            
            # Строим запрос с пагинацией и сортировкой
            sort_direction = pymongo.ASCENDING if task_filter.sort_order == "asc" else pymongo.DESCENDING
            
            cursor = self.collection.find(mongo_filter).sort(
                task_filter.sort_by, sort_direction
            ).skip(task_filter.offset).limit(task_filter.limit)
            
            tasks = []
            async for task_doc in cursor:
                task_doc["id"] = str(task_doc.pop("_id"))
                tasks.append(Task(**task_doc))
            
            return tasks, total_count
            
        except Exception as e:
            print(f"Error in list_tasks: {e}")
            return [], 0

    async def change_status(self, task_id: str, new_status: TaskStatus, changed_by: str, comment: Optional[str] = None) -> Optional[Task]:
        """Изменение статуса заявки"""
        try:
            if not ObjectId.is_valid(task_id):
                return None
            
            update_doc = {
                "status": new_status.value,
                "updated_at": datetime.now()
            }
            
            # Устанавливаем временные метки для переходов
            if new_status == TaskStatus.ASSIGNED:
                update_doc["assigned_at"] = datetime.now()
            elif new_status == TaskStatus.IN_PROGRESS:
                update_doc["started_at"] = datetime.now()
            elif new_status == TaskStatus.COMPLETED:
                update_doc["completed_at"] = datetime.now()
            elif new_status == TaskStatus.CLOSED:
                update_doc["closed_at"] = datetime.now()
            elif new_status == TaskStatus.REJECTED:
                 update_doc["rejected_at"] = datetime.now() # Добавлено для полноты
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": update_doc}
            )
            
            if result.modified_count:
                return await self.get_task(task_id)
            return None # Добавлен return None если не было изменений

        except Exception as e:
            print(f"Error in change_status: {e}")
            return None

    async def assign_task(self, task_id: str, assigned_to: str, assigned_by: str, comment: Optional[str] = None) -> Optional[Task]:
        """Назначение исполнителя"""
        try:
            if not ObjectId.is_valid(task_id):
                return None
            
            update_doc = {
                "assigned_to": assigned_to,
                "assigned_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": update_doc}
            )
            
            if result.modified_count:
                return await self.get_task(task_id)
            return None
            
        except Exception as e:
            print(f"Error in assign_task: {e}")
            return None

    async def rate_task(self, task_id: str, rating: int, comment: Optional[str], rated_by: str) -> Optional[Task]:
        """Оценка выполненной заявки"""
        try:
            if not ObjectId.is_valid(task_id):
                return None
            
            update_doc = {
                "rating": rating,
                "rating_comment": comment,
                "rated_by": rated_by,
                "rated_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            result = await self.collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": update_doc}
            )
            
            if result.modified_count:
                return await self.get_task(task_id)
            return None
            
        except Exception as e:
            print(f"Error in rate_task: {e}")
            return None

    async def get_task_statistics(self, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Получение статистики по заявкам"""
        try:
            pipeline = []
            
            # Применяем фильтры если они есть
            if filters:
                match_stage = {}
                if filters.get("date_from"):
                    match_stage["created_at"] = {"$gte": datetime.fromisoformat(filters["date_from"].replace('Z', '+00:00'))}
                if filters.get("date_to"):
                    if "created_at" not in match_stage:
                        match_stage["created_at"] = {}
                    match_stage["created_at"]["$lte"] = datetime.fromisoformat(filters["date_to"].replace('Z', '+00:00'))
                
                if match_stage:
                    pipeline.append({"$match": match_stage})
            
            # Группировка для подсчета статистик
            pipeline.extend([
                {
                    "$group": {
                        "_id": None,
                        "total_tasks": {"$sum": 1},
                        "new_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "new"]}, 1, 0]}},
                        "assigned_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "assigned"]}, 1, 0]}},
                        "in_progress_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "in_progress"]}, 1, 0]}},
                        "completed_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "completed"]}, 1, 0]}},
                        "closed_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "closed"]}, 1, 0]}},
                        "rejected_tasks": {"$sum": {"$cond": [{"$eq": ["$status", "rejected"]}, 1, 0]}},
                        "avg_rating": {"$avg": "$rating"},
                        "total_rated": {"$sum": {"$cond": [{"$ne": ["$rating", None]}, 1, 0]}}
                    }
                }
            ])
            
            result = await self.collection.aggregate(pipeline).to_list(1)
            
            if result:
                stats = result[0]
                stats.pop("_id", None)  # Убираем служебное поле, если оно есть
                return stats
            else:
                return {
                    "total_tasks": 0,
                    "new_tasks": 0,
                    "assigned_tasks": 0,
                    "in_progress_tasks": 0,
                    "completed_tasks": 0,
                    "closed_tasks": 0,
                    "rejected_tasks": 0,
                    "avg_rating": None,
                    "total_rated": 0
                }
                
        except Exception as e:
            print(f"Error in get_task_statistics: {e}")
            return {}

# Конец файла task_repository.py