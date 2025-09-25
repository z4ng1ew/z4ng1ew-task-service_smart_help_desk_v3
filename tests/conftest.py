# tests/conftest.py
import json
import pytest
import os
# Используем requests для HTTP-запросов
# Убедись, что он установлен: pip install requests
import requests

# --- Фикстуры для загрузки тестовых данных ---
@pytest.fixture(scope="session")
def task_test_data():
    """Загружает тестовые данные для заявок из файла."""
    # Используем __file__ для получения пути к этому файлу (conftest.py),
    # затем поднимаемся на уровень вверх (os.pardir) и заходим в data.
    # Это делает путь независимым от того, откуда запущен pytest.
    file_path = os.path.join(os.path.dirname(__file__), "data", "task_data.json")
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# --- Фикстуры для симуляции HTTP-клиента ---
@pytest.fixture(scope="session")
def api_base_url():
    """Базовый URL для API."""
    # Используем переменную окружения, если она задана
    # В CI/CD это будет http://task-service-api:8000
    # Локально это может быть http://localhost:8000
    return os.getenv("API_BASE_URL", "http://localhost:8000")

@pytest.fixture
def api_client(api_base_url):
    """Создает сессию requests для взаимодействия с API."""
    session = requests.Session()
    # session.headers.update({'Content-Type': 'application/json'})
    yield session
    session.close()

# --- Фикстуры для пользователей ---
# Предполагается, что эти ID понимаются твоим API Gateway или Auth Middleware.
# В реальном приложении это могли бы быть JWT токены.
@pytest.fixture
def user_student():
    return "user_student_001"

@pytest.fixture
def user_dispatcher():
    return "user_dispatcher_001"

@pytest.fixture
def user_executor():
    return "electrician_01"

@pytest.fixture
def user_manager():
    return "user_manager_001"

# --- Вспомогательные функции для проверок ---
def validate_response_status(response, expected_status_code):
    """Проверяет статус ответа."""
    # Используем repr(response.text) для безопасного вывода, на случай если текст длинный или содержит спецсимволы.
    assert response.status_code == expected_status_code, \
        f"Expected status {expected_status_code}, got {response.status_code}. Response text: {repr(response.text)}"

def validate_task_response_structure(task_data):
    """Проверяет базовую структуру ответа с задачей."""
    required_fields = ['id', 'task_number', 'title', 'status', 'created_at', 'created_by', 'priority', 'category', 'location_id']
    for field in required_fields:
        assert field in task_data, f"Required field '{field}' is missing in task response"

# --- Фикстура для создания тестовой задачи ---
@pytest.fixture
def created_task_id(api_client, api_base_url, task_test_data, user_student):
    """Создает тестовую задачу и возвращает её ID. Используется как зависимость в других тестах."""
    data = task_test_data["valid_new_task"]
    headers = {"X-User-Id": user_student}
    
    # --- Act ---
    response = api_client.post(f"{api_base_url}/api/v1/tasks/", json=data, headers=headers)
    
    # --- Assert внутри фикстуры ---
    # ВАЖНО: Если это утверждение провалится, тест, зависящий от этой фикстуры, получит ERROR, а не FAIL.
    # Это приемлемо, так как без созданной задачи тест не может быть выполнен.
    validate_response_status(response, 201) 
    
    task_response = response.json()
    validate_task_response_structure(task_response)
    
    # --- Return ---
    return task_response["id"]
