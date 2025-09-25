
1) Сначала запустить докер.

2) Запустите MongoDB в контейнере:
docker run -d --name mongodb -p 27017:27017 -v mongodb_data:/data/db mongo:latest





## Локальный запуск
```bash

pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python -m pip install requests pytest
python -m pip install uvicorn[standard]
pip install fastapi uvicorn
pip install motor







---------
# На windows:

py -m venv venv
venv\scripts\activate
venv\Scripts\activate



pip install -r requirements.txt

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug  - лог


pytest --cov=app --cov-report=term-missing  - сделать тесты с покрытием и логированием , скомбинировать


uvicorn main:app --reload  





------tests

python -m pip install requests pytest
pytest -v   



# Запустить все тесты в файле
pytest tests/integration/test_task_api.py -v

# Запустить конкретный тест
pytest tests/integration/test_task_api.py::TestTaskAPI::test_update_task_success -v

# Запустить все тесты в папке integration
pytest tests/integration/ -v

-------
py -m venv venv
venv\scripts\activate
venv\Scripts\activate
--------------unit-tests


# Запустить только unit-тесты
pytest tests/unit/ -v


# unit-test - с покрытием
pytest tests/unit/ -v --cov=app --cov-report=term-missing

# добавьте флаг --cov-fail-under=80, который провалит сборку, если покрытие будет ниже 80%
pytest tests/unit/ -v --cov=app --cov-report=term-missing --cov-fail-under=80

# Запустить unit-тесты для сервисов
pytest tests/unit/domain/test_services.py -v

# Запустить все тесты
pytest -v --cov=app --cov-report=term-missing


--------------






git add .
git commit -m "fix curl in yml"
git push




deactivate



---------------------




Swagger UI (автодоки): http://127.0.0.1:8000/docs
ReDoc: http://127.0.0.1:8000/redoc



Установи MongoDB локально или используй Docker:
docker run --name mongo-helpdesk -p 27017:27017 -d mongo:7




# удалить процессы

tasklist | findstr uvicorn
taskkill /PID 6784 /F




curl.exe -X GET "http://localhost:8000/api/v1/tasks/ID_%D0%AF__%D0%A2%D0%A2_%D0%AB%D0%A8" -H "accept: application/json" -H "X-User-Id: user_test_1"



curl.exe -X GET "http://localhost:8000/api/v1/tasks/ID_%D0%AF__%D0%A2%D0%A2_%D0%AB%D0%A8" `
  -H "accept: application/json" `
  -H "X-User-Id: user_test_1"


INFO:     127.0.0.1:58719 - "GET /openapi.json HTTP/1.1" 200 OK
2025-09-13 12:15:21,102 - app.presentation.routers - INFO - Getting task with ID: 'ID_Я__ТТ_ЫШ' for user: 'user_test_1'
2025-09-13 12:15:21,102 - app.infrastructure.repositories - INFO - Searching task by task_number: ID_Я__ТТ_ЫШ
2025-09-13 12:15:21,105 - app.infrastructure.repositories - INFO - Task not found: ID_Я__ТТ_ЫШ
2025-09-13 12:15:21,106 - app.presentation.routers - INFO - Task not found: 'ID_Я__ТТ_ЫШ'
INFO:     127.0.0.1:58724 - "GET /api/v1/tasks/ID_%D0%AF__%D0%A2%D0%A2_%D0%AB%D0%A8 HTTP/1.1" 404 Not Found
2025-09-13 12:15:23,379 - app.presentation.routers - INFO - Getting task with ID: 'ID_Я__ТТ_ЫШ' for user: 'user_test_1'
2025-09-13 12:15:23,379 - app.infrastructure.repositories - INFO - Searching task by task_number: ID_Я__ТТ_ЫШ
2025-09-13 12:15:23,382 - app.infrastructure.repositories - INFO - Task not found: ID_Я__ТТ_ЫШ
2025-09-13 12:15:23,382 - app.presentation.routers - INFO - Task not found: 'ID_Я__ТТ_ЫШ'
INFO:     127.0.0.1:58726 - "GET /api/v1/tasks/ID_%D0%AF__%D0%A2%D0%A2_%D0%AB%D0%A8 HTTP/1.1" 404 Not Found


- нормальное поведение









# Удалить все __pycache__ рекурсивно
Get-ChildItem -Recurse -Force -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force

# Удалить виртуальное окружение
Remove-Item -Recurse -Force .\venv
















curl.exe -X POST "http://localhost:8000/api/v1/tasks/" `
-H "accept: application/json" `
-H "Content-Type: application/json" `
-H "X-User-Id: user_student_001" `
-d "@tests\fixtures\task_data_simple.json"

- тесты из task_data_simple.json


curl.exe -X POST "http://localhost:8000/api/v1/tasks/" `
>> -H "accept: application/json" `
>> -H "Content-Type: application/json" `
>> -H "X-User-Id: user_student_001" `
>> -d "@tests\fixtures\task_data_simple.json"



- последний на 21:49






##--------------------------------------------------------------------------
Domain (абстракции) ← зависит от → Infrastructure (реализации)
         ↑                               ↓
    Presentation ← инжектирует через → Dependency Injection





    ----------------------------------------деплой


  **Подготовка к деплою 20 сентября:**
    *   Убедись, что **все манифесты** в `k8s/` **исправлены** (образ, `MONGO_URI`, `host` в ingress).
    *   Убедись, что **Docker-образ опубликован**.
    *   Подготовь **инструкцию** или **скрипт** для быстрого деплоя:
        ```bash
        # Пример скрипта deploy.sh
        #!/bin/bash
        echo "Deploying task-service..."
        kubectl apply -f k8s/
        echo "Deployment complete. Check status with: kubectl get pods"
        ```
    *   **Проверь документацию** от организаторов по поводу:
        *   Имени сервиса MongoDB (`mongodb-service`? `mongo.default.svc.cluster.local`?).
        *   Наличия Keycloak и его параметров подключения.
        *   Требований к `ingress.host`.








# ./deploy.sh    - команда запуска деплоя



git add -f tests/data/task_data.json   - принудительно запушить.
















**1. Подготовить манифесты Kubernetes (`k8s/`) для `task-service`**

Создай папку `k8s/task-service/` и помести туда манифесты. MongoDB, Keycloak и Ingress уже есть.

**`k8s/task-service/deployment.yaml`**

```yaml
# k8s/task-service/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: task-service-deployment
  labels:
    app: task-service
spec:
  replicas: 1
  selector:
    matchLabels:
      app: task-service
  template:
    metadata:
      labels:
        app: task-service
    spec:
      containers:
      - name: task-service
        image: your-docker-hub-username/task-service:latest # ЗАМЕНИ НА СВОЙ ОБРАЗ
        ports:
        - containerPort: 8000
          name: http
        env:
        # Настрой переменные окружения для подключения к MongoDB и Keycloak
        # Эти значения должны соответствовать Service именам в кластере
        - name: MONGO_URI
          value: "mongodb://mongodb-service:27017/taskdb" # Имя сервиса MongoDB
        - name: KEYCLOAK_URL
          value: "http://keycloak-service:8080" # Имя сервиса Keycloak
        - name: KEYCLOAK_REALM
          value: "task-realm"
        - name: KEYCLOAK_CLIENT_ID
          value: "task-service"
        # Добавь другие переменные окружения, если они используются
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 10

```

**`k8s/task-service/service.yaml`**

```yaml
# k8s/task-service/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: task-service
  labels:
    app: task-service
spec:
  selector:
    app: task-service
  ports:
    - protocol: TCP
      port: 80 # Порт сервиса внутри кластера
      targetPort: 8000 # Порт контейнера
  type: ClusterIP # Внутренний доступ в кластере

```

**6. (Опционально) Обновить Ingress для `task-service`**

Если у тебя уже есть общий Ingress, убедись, что он включает маршрут для `task-service`.

**Пример обновления существующего `ingress.yaml` (если он общий):**

```yaml
# ingress.yaml (общий для всех сервисов)
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: main-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: 1337ops.h2.codecrafting.ru
    http:
      paths:
      # --- ДОБАВИТЬ ЭТОТ БЛОК ---
      - path: /api/v1/tasks
        pathType: Prefix
        backend:
          service:
            name: task-service # Имя сервиса task-service
            port:
              number: 80
      # --- КОНЕЦ ДОБАВЛЕНИЯ ---
      # ... (другие пути для других сервисов, например, web-dashboard) ...
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web-dashboard-service # Имя сервиса веб-дашборда
            port:
              number: 80

```

**7. Собрать и загрузить Docker-образ**

Убедись, что `Dockerfile` в корне проекта корректен, и собери образ:

```bash
# В корне проекта (где лежит Dockerfile)
docker build -t your-docker-hub-username/task-service:latest .
docker push your-docker-hub-username/task-service:latest
```

**8. Применить манифесты в Kubernetes**

```bash
# Убедись, что kubectl настроен на правильный контекст
kubectl config use-context admin-1337ops-1337ops-context

# Примени манифесты task-service
kubectl apply -f k8s/task-service/

# Проверь статус
kubectl get pods -l app=task-service
kubectl get service task-service
```

**9. Протестировать**

После того, как под запустится (`Running`), протестируй API:

```bash
# Через port-forward
kubectl port-forward service/task-service 8000:80
# В другом терминале
curl http://localhost:8000/health
```

Или, если Ingress настроен, просто перейди в браузере:

```
https://1337ops.h2.codecrafting.ru/api/v1/tasks/
```





сделать это сначала:

docker build -t zangievmovsar/task-service:latest .
docker imagees
cd .\k8s\

# Иван кузнецов рекомендует эту команду
kubectl apply -f .\deployment.yaml

# почему не работает эта ?
kubectl config get-context    