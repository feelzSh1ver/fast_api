from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from src.infrastructure.database.database import get_db
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.core.security import decode_access_token
from src.core.exceptions.database_exceptions import UserNotFoundError
from src.schemas.users import User

security = HTTPBearer(auto_error=False)


async def get_current_user(
        credentials=Depends(security),
        db: Session = Depends(get_db)
) -> User:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    repo = UserRepository()
    try:
        user = repo.get_by_id(db, int(user_id_str))
        return User.model_validate(user)
    except (UserNotFoundError, ValueError):
        raise HTTPException(status_code=404, detail="User not found")


class RoleChecker:
    """Зависимость для проверки ролей пользователя"""

    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    async def __call__(self, user: User = Depends(get_current_user)):
        if "admin" in self.allowed_roles and not user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Доступ запрещен: требуются права администратора"
            )
        return user


# Создаем объект для использования в роутах
allow_admin_only = RoleChecker(["admin"])