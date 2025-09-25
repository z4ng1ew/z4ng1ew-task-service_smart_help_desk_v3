# tests/test_integration/test_task_api.py
import pytest

class TestTaskAPI:
    """Интеграционные тесты для API заявок."""

    def test_create_task_success(self, api_client, api_base_url, task_test_data, user_student):
        """UC002: Успешное создание заявки."""
        # Arrange
        data = task_test_data["valid_new_task"]
        headers = {"X-User-Id": user_student}

        # Act
        response = api_client.post(f"{api_base_url}/api/v1/tasks/", json=data, headers=headers)

        # Assert
        assert response.status_code == 201
        task_response = response.json()
        # Пример проверки структуры
        assert "id" in task_response
        assert task_response["title"] == data["title"]
        assert task_response["status"] == "new"

    def test_get_task_success(self, api_client, api_base_url, created_task_id, user_student):
        """UC003: Успешное получение заявки по ID."""
        # Arrange
        headers = {"X-User-Id": user_student}

        # Act
        response = api_client.get(f"{api_base_url}/api/v1/tasks/{created_task_id}", headers=headers)

        # Assert
        assert response.status_code == 200
        task_response = response.json()
        assert task_response["id"] == created_task_id

    def test_get_task_not_found(self, api_client, api_base_url, user_student):
        """Проверка получения 404 для несуществующей заявки."""
        # Arrange
        non_existent_id = "T-2025-99999"
        headers = {"X-User-Id": user_student}

        # Act
        response = api_client.get(f"{api_base_url}/api/v1/tasks/{non_existent_id}", headers=headers)

        # Assert
        assert response.status_code == 404

    def test_assign_task_success(self, api_client, api_base_url, created_task_id, task_test_data, user_dispatcher, user_executor):
        """UC008: Успешное назначение исполнителя."""
        # Arrange
        data = task_test_data["valid_assign_request"]
        headers = {"X-User-Id": user_dispatcher}

        # Act
        response = api_client.patch(f"{api_base_url}/api/v1/tasks/{created_task_id}/assign", json=data, headers=headers)

        # Assert
        assert response.status_code == 200
        task_response = response.json()
        assert task_response["assigned_to"] == user_executor
        assert task_response["status"] == "assigned"

    # --- ИСПРАВЛЕНИЕ НАЧИНАЕТСЯ ЗДЕСЬ ---
    # Следующая функция должна быть на том же уровне отступа, что и предыдущая

    def test_update_task_success(self, api_client, api_base_url, created_task_id, task_test_data, user_student):
        """Проверка успешного обновления заявки."""
        # Arrange
        data = task_test_data["valid_task_update"]
        headers = {"X-User-Id": user_student}
        url = f"{api_base_url}/api/v1/tasks/{created_task_id}"

        # Act
        response = api_client.put(url, json=data, headers=headers)

        # Assert
        assert response.status_code == 200
        updated_task = response.json()
        assert updated_task["id"] == created_task_id
        assert updated_task["description"] == data["description"]
        assert updated_task["priority"] == data["priority"]
        # Проверим, что другие поля не изменились неожиданно
        # assert updated_task["title"] == task_test_data["valid_new_task"]["title"] # Пример
        # updated_at должен был измениться
        # created_at должен остаться прежним (проверка сложнее из-за точности времени)

    def test_delete_task_success(self, api_client, api_base_url, created_task_id, user_student):
        """Проверка успешного удаления заявки."""
        # Arrange
        headers = {"X-User-Id": user_student}
        url = f"{api_base_url}/api/v1/tasks/{created_task_id}"

        # Act
        response = api_client.delete(url, headers=headers)

        # Assert
        assert response.status_code == 204

        # Проверим, что задача действительно удалена
        get_response = api_client.get(url, headers=headers)
        assert get_response.status_code == 404

    def test_rate_task_success(self, api_client, api_base_url, created_task_id, task_test_data, user_student, user_executor, user_dispatcher): # <-- ДОБАВИЛ user_dispatcher
        """UC032: Успешная оценка выполненной заявки."""
        # Arrange: Сначала нужно завершить задачу
        # Назначаем
        assign_data = task_test_data["valid_assign_request"]
        assign_headers = {"X-User-Id": user_dispatcher} # <-- ТЕПЕРЬ ОПРЕДЕЛЕН
        api_client.patch(f"{api_base_url}/api/v1/tasks/{created_task_id}/assign", json=assign_data, headers=assign_headers)
        # Начинаем
        start_data = task_test_data["valid_start_comment"]
        start_headers = {"X-User-Id": user_executor}
        api_client.post(f"{api_base_url}/api/v1/tasks/{created_task_id}/start", json=start_data, headers=start_headers)
        # Завершаем
        complete_data = task_test_data["valid_complete_request"]
        complete_headers = {"X-User-Id": user_executor}
        complete_response = api_client.post(f"{api_base_url}/api/v1/tasks/{created_task_id}/complete", json=complete_data, headers=complete_headers)
        assert complete_response.status_code == 200

        rate_data = task_test_data["valid_rating_request"]
        rate_headers = {"X-User-Id": user_student} # Заявитель оценивает
        rate_url = f"{api_base_url}/api/v1/tasks/{created_task_id}/rating"

        # Act
        response = api_client.post(rate_url, json=rate_data, headers=rate_headers)

        # Assert
        assert response.status_code == 200
        task_response = response.json()
        assert task_response["id"] == created_task_id
        assert task_response["rating"] == rate_data["rating"]
        assert task_response["rating_comment"] == rate_data["comment"]
        assert task_response["rated_at"] is not None
        assert task_response["rated_by"] == user_student
        # started_by? Если возвращается, тоже можно проверить

    def test_complete_task_success(self, api_client, api_base_url, created_task_id, task_test_data, user_dispatcher, user_executor):
        """UC008: Успешное завершение работы над заявкой."""
        # Arrange: Сначала нужно НАЗНАЧИТЬ задачу, а потом НАЧАТЬ её
        # --- ДОБАВИТЬ НАЗНАЧЕНИЕ ---
        assign_data = task_test_data["valid_assign_request"]
        assign_headers = {"X-User-Id": user_dispatcher}
        assign_response = api_client.patch(f"{api_base_url}/api/v1/tasks/{created_task_id}/assign", json=assign_data, headers=assign_headers)
        assert assign_response.status_code == 200
        # --- КОНЕЦ НАЗНАЧЕНИЯ ---
        
        # Затем начинаем задачу
        start_data = task_test_data["valid_start_comment"]
        start_headers = {"X-User-Id": user_executor}
        start_response = api_client.post(f"{api_base_url}/api/v1/tasks/{created_task_id}/start", json=start_data, headers=start_headers)
        assert start_response.status_code == 200 # <-- ЭТОТ ASSERT ДОЛЖЕН ПРОЙТИ ТЕПЕРЬ

        complete_data = task_test_data["valid_complete_request"]
        complete_headers = {"X-User-Id": user_executor} # Исполнитель завершает работу
        complete_url = f"{api_base_url}/api/v1/tasks/{created_task_id}/complete"

        # Act
        response = api_client.post(complete_url, json=complete_data, headers=complete_headers)

        # Assert
        assert response.status_code == 200
        task_response = response.json()
        assert task_response["id"] == created_task_id
        assert task_response["status"] == "completed"
        assert task_response["completed_at"] is not None
        assert task_response["actual_hours"] == complete_data["actual_hours"]
        # completed_by? Если возвращается, тоже можно проверить

