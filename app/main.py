# app/main.py
"""
Main entry point for the Task Service application.
This file should only contain the bare minimum code to bootstrap the application.
All configuration, setup, and lifecycle management should be delegated to other modules.
"""

# 1. Импорт только того, что необходимо для запуска
from fastapi import FastAPI
# 2. Импорт функции, которая делает всю работу по инициализации
from .presentation.bootstrap import initialize_app

# --- ТОЛЬКО создание экземпляра ---
app: FastAPI = FastAPI()

# --- ТОЛЬКО вызов функции инициализации ---
# Вся логика подключения middleware, роутеров, событий и т.д.
# находится внутри `initialize_app`.
initialize_app(app)

# --- ВСЁ. Никакой другой логики. ---
# Никаких @app.on_event, @app.get("/"), create_indexes, CORS настройки тут быть не должно.

if __name__ == "__main__":
    # Этот блок обычно не используется с uvicorn, но оставлен для полноты
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
