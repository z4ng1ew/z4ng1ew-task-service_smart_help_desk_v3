# tests/unit/domain/test_services.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.domain.services import TaskService
from app.domain.models import Task, TaskStatus, TaskCategory, TaskPriority
from datetime import datetime

class TestTaskService:
    """Unit-тесты для TaskService."""

    @pytest.fixture
    def mock_task_repository(self):
        """Фикстура для мокированного репозитория задач."""
        return AsyncMock()

    @pytest.fixture
    def mock_history_repository(self):
        """Фикстура для мокированного репозитория истории."""
        return AsyncMock()

    @pytest.fixture
    def task_service(self, mock_task_repository, mock_history_repository):
        """Фикстура для экземпляра TaskService с замоканными зависимостями."""
        return TaskService(mock_task_repository, mock_history_repository)

    @pytest.fixture
    def sample_task_dict(self):
        """Фикстура для тестовых данных задачи в виде словаря."""
        return {
            "title": "Не работает розетка",
            "description": "Не работает розетка у доски в аудитории 205",
            "category": "electrical",
            "location_id": "room_205",
            "priority": "high",
        }

    @pytest.fixture
    def sample_task(self, sample_task_dict):
        """Фикстура для тестовой модели задачи."""
        task = Task(
            id="68c7d3f129da4748196b8fa9",
            task_number="T-2024-00001",
            title=sample_task_dict["title"],
            description=sample_task_dict["description"],
            category=sample_task_dict["category"],
            location_id=sample_task_dict["location_id"],
            location_path=None,
            status=TaskStatus.NEW,
            priority=sample_task_dict["priority"],
            created_by="user_student_001",
            assigned_to=None,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            assigned_at=None,
            started_at=None,
            completed_at=None,
            closed_at=None,
            due_date=None,
            attachments=[],
            rating=None,
            rating_comment=None,
            rated_at=None,
            rated_by=None,
            tags=[],
            estimated_hours=None,
            actual_hours=None,
        )
        return task

    # --- ТЕСТЫ ДЛЯ create_task ---

    @pytest.mark.asyncio
    async def test_create_task_success(self, task_service, mock_task_repository, mock_history_repository, sample_task_dict):
        """Проверка успешного создания задачи."""
        # Arrange
        user_id = "user_student_001"
        created_task_mock = MagicMock(spec=Task)
        created_task_mock.id = "68c7d3f129da4748196b8fa9"
        created_task_mock.title = sample_task_dict["title"]
        created_task_mock.status = TaskStatus.NEW
        mock_task_repository.create_task.return_value = created_task_mock

        # Act
        result = await task_service.create_task(sample_task_dict, user_id)

        # Assert
        assert result == created_task_mock
        mock_task_repository.create_task.assert_called_once()
        # Проверяем, что задача была создана с правильными параметрами
        args, kwargs = mock_task_repository.create_task.call_args
        task_arg = args[0] if args else kwargs.get('task')
        assert isinstance(task_arg, Task)
        assert task_arg.title == sample_task_dict["title"]
        assert task_arg.created_by == user_id
        assert task_arg.status == TaskStatus.NEW
        
        mock_history_repository.create_history_record.assert_called_once()
        args, kwargs = mock_history_repository.create_history_record.call_args
        history_arg = args[0] if args else kwargs.get('history')
        assert history_arg.action == "task_created"
        assert history_arg.task_id == created_task_mock.id
        assert history_arg.changed_by == user_id

    # --- ТЕСТЫ ДЛЯ get_task ---

    @pytest.mark.asyncio
    async def test_get_task_success(self, task_service, mock_task_repository, sample_task):
        """Проверка успешного получения задачи."""
        # Arrange
        task_id = sample_task.id
        mock_task_repository.get_task.return_value = sample_task

        # Act
        result = await task_service.get_task(task_id)

        # Assert
        assert result == sample_task
        mock_task_repository.get_task.assert_called_once_with(task_id)

    @pytest.mark.asyncio
    async def test_get_task_not_found(self, task_service, mock_task_repository):
        """Проверка получения None для несуществующей задачи."""
        # Arrange
        task_id = "non-existent-id"
        mock_task_repository.get_task.return_value = None

        # Act
        result = await task_service.get_task(task_id)

        # Assert
        assert result is None
        mock_task_repository.get_task.assert_called_once_with(task_id)

    # --- ТЕСТЫ ДЛЯ delete_task ---

    @pytest.mark.asyncio
    async def test_delete_task_success(self, task_service, mock_task_repository, mock_history_repository, sample_task):
        """Проверка успешного удаления задачи."""
        # Arrange
        task_id = sample_task.id
        user_id = "user_admin_001"
        mock_task_repository.get_task.return_value = sample_task
        mock_task_repository.delete_task.return_value = True

        # Act
        result = await task_service.delete_task(task_id, user_id)

        # Assert
        assert result is True
        mock_task_repository.get_task.assert_called_once_with(task_id)
        mock_task_repository.delete_task.assert_called_once_with(task_id)
        mock_history_repository.create_history_record.assert_called_once()
        args, kwargs = mock_history_repository.create_history_record.call_args
        history_arg = args[0] if args else kwargs.get('history')
        assert history_arg.action == "task_deleted"
        assert history_arg.task_id == task_id
        assert history_arg.changed_by == user_id
        # ИСПРАВЛЕНО: sample_task.status уже строка, .value не нужен
        assert history_arg.old_value == sample_task.status # <-- УБРАЛИ .value
        # Проверяем, что .value используется правильно ВНУТРИ TaskService.delete_task
        # Это проверяется косвенно через то, что old_value записалось правильно

    @pytest.mark.asyncio
    async def test_delete_task_not_found(self, task_service, mock_task_repository, mock_history_repository):
        """Проверка удаления несуществующей задачи."""
        # Arrange
        task_id = "non-existent-id"
        user_id = "user_admin_001"
        mock_task_repository.get_task.return_value = None

        # Act
        result = await task_service.delete_task(task_id, user_id)

        # Assert
        assert result is False
        mock_task_repository.get_task.assert_called_once_with(task_id)
        mock_task_repository.delete_task.assert_not_called()
        mock_history_repository.create_history_record.assert_not_called()

    # --- ТЕСТЫ ДЛЯ change_status ---

    @pytest.mark.asyncio
    async def test_change_status_success(self, task_service, mock_task_repository, sample_task):
        """Проверка успешного изменения статуса задачи."""
        # Arrange
        task_id = sample_task.id
        new_status = TaskStatus.ASSIGNED
        user_id = "user_dispatcher_001"
        comment = "Заявка назначена исполнителю"
        
        # Создаем копию задачи с новым статусом
        updated_task_mock = MagicMock(spec=Task)
        updated_task_mock.id = sample_task.id
        updated_task_mock.status = new_status
        
        mock_task_repository.get_task.return_value = sample_task
        # Мокаем is_valid_status_transition, чтобы разрешить переход
        with patch('app.domain.services.is_valid_status_transition', return_value=True):
            mock_task_repository.change_status.return_value = updated_task_mock

            # Act
            result = await task_service.change_status(task_id, new_status, user_id, comment)

            # Assert
            assert result == updated_task_mock
            mock_task_repository.get_task.assert_called_once_with(task_id)
            mock_task_repository.change_status.assert_called_once_with(task_id, new_status, user_id, comment)

    @pytest.mark.asyncio
    async def test_change_status_invalid_transition(self, task_service, mock_task_repository, sample_task):
        """Проверка ошибки при недопустимом переходе статуса."""
        # Arrange
        task_id = sample_task.id
        new_status = TaskStatus.COMPLETED # Недопустимый переход из NEW
        user_id = "user_dispatcher_001"
        comment = "Заявка завершена"
        
        mock_task_repository.get_task.return_value = sample_task
        # Мокаем is_valid_status_transition, чтобы запретить переход
        with patch('app.domain.services.is_valid_status_transition', return_value=False):
            # Act & Assert
            with pytest.raises(ValueError, match=r"Неверный переход статуса"):
                await task_service.change_status(task_id, new_status, user_id, comment)
            
            mock_task_repository.get_task.assert_called_once_with(task_id)
            mock_task_repository.change_status.assert_not_called()

    # --- ТЕСТЫ ДЛЯ assign_task ---

    @pytest.mark.asyncio
    async def test_assign_task_new_to_assigned(self, task_service, mock_task_repository, sample_task):
        """Проверка назначения задачи со статусом NEW."""
        # Arrange
        task_id = sample_task.id
        assigned_to = "electrician_01"
        assigned_by = "user_dispatcher_001"
        comment = "Назначаю Иванову И.И."
        
        # Создаем копию задачи с новым статусом и исполнителем
        assigned_task_mock = MagicMock(spec=Task)
        assigned_task_mock.id = sample_task.id
        assigned_task_mock.status = TaskStatus.ASSIGNED
        assigned_task_mock.assigned_to = assigned_to
        
        sample_task.status = TaskStatus.NEW # Убедимся, что статус NEW
        mock_task_repository.get_task.return_value = sample_task
        # Мокаем последовательные вызовы change_status и assign_task
        mock_task_repository.change_status = AsyncMock(return_value=assigned_task_mock)
        mock_task_repository.assign_task = AsyncMock(return_value=assigned_task_mock)

        # Act
        result = await task_service.assign_task(task_id, assigned_to, assigned_by, comment)

        # Assert
        assert result == assigned_task_mock
        mock_task_repository.get_task.assert_called_once_with(task_id)
        mock_task_repository.change_status.assert_called_once_with(
            task_id, TaskStatus.ASSIGNED, assigned_by, comment or "Заявка назначена исполнителю"
        )
        mock_task_repository.assign_task.assert_called_once_with(
            task_id, assigned_to, assigned_by, comment
        )

    # ... (можно добавить больше тестов для других методов сервиса: start_task, complete_task, rate_task, get_my_tasks и т.д.)
