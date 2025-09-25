# app/presentation/routers/common.py
from fastapi import HTTPException, status, Header
from ..dependencies import get_task_service
from typing import Optional

def get_current_user_id(x_user_id: Optional[str] = Header(None)) -> str:
    """Извлекает ID пользователя из заголовка (должен устанавливаться API Gateway)"""
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User ID not found in headers"
        )
    return x_user_id