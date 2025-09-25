# app/presentation/bootstrap.py
"""
Module responsible for bootstrapping the FastAPI application.
This includes setting up middleware, connecting routers, registering lifecycle events, etc.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..core.database import db as core_db
from .routers import attach_to_app
# Импортируем функцию создания индексов из инфраструктуры
from ..infrastructure.database import create_indexes_on_startup

def initialize_app(app: FastAPI) -> None:
    """
    Performs all necessary setup for the FastAPI application instance.
    This is the central place for application configuration.
    """
    # --- Setup Middleware ---
    _setup_middleware(app)

    # --- Setup Routers ---
    _setup_routers(app)

    # --- Setup Lifecycle Events ---
    _setup_lifecycle_events(app)

    # --- Setup Root Endpoints ---
    _setup_root_endpoints(app)

def _setup_middleware(app: FastAPI) -> None:
    """Configures global middleware like CORS."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=["*"],
    )

def _setup_routers(app: FastAPI) -> None:
    """Attaches all API routers to the application."""
    attach_to_app(app)

def _setup_lifecycle_events(app: FastAPI) -> None:
    """Registers startup and shutdown event handlers."""
    
    @app.on_event("startup")
    async def startup_event():
        await core_db.connect()
        try:
            await core_db.client.admin.command('ping')
            print("✅ Successfully connected to MongoDB")
            await create_indexes_on_startup(core_db) # <-- Вызов функции из infrastructure
            print("✅ Database indexes created")
        except Exception as e:
            print(f"❌ Error connecting to MongoDB: {e}")
            raise

    @app.on_event("shutdown")
    async def shutdown_event():
        await core_db.disconnect()
        print("📤 MongoDB connection closed")

def _setup_root_endpoints(app: FastAPI) -> None:
    """Defines application-level root endpoints like / and /health."""
    
    @app.get("/")
    async def root():
        return {
            "service": "Task Service",
            "version": "1.0.0",
            "description": "Микросервис для управления заявками АХО академии",
            # ... (остальные данные) ...
        }

    @app.get("/health")
    async def health_check():
        db_status = "connected"
        try:
            if core_db.client:
                await core_db.client.admin.command('ping')
            else:
                db_status = "disconnected"
        except:
            db_status = "error"
        return {
            "status": "healthy" if db_status == "connected" else "unhealthy",
            "service": "task-service",
            "database": db_status,
        }
