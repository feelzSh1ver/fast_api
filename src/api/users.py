from fastapi import APIRouter, status, HTTPException, Depends
from src.schemas.users import User, UserCreate, UserUpdate
from src.domain.user.use_cases.get_user import GetUsersUseCase
from src.domain.user.use_cases.get_user_by_id import GetUserByIdUseCase
from src.domain.user.use_cases.create_user import CreateUserUseCase
from src.domain.user.use_cases.update_user import UpdateUserUseCase
from src.domain.user.use_cases.delete_user import DeleteUserUseCase
from src.core.exceptions.domain_exceptions import (
    UserNotFoundError, UserAlreadyExistsError
)
from src.api.auth_dependencies import get_current_user, allow_admin_only
from src.core.logging_config import get_logger

logger = get_logger("users")

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=list[User], dependencies=[Depends(allow_admin_only)])
async def get_users():
    """Только админ видит всех"""
    return await GetUsersUseCase().execute()

@router.get("/{user_id}", response_model=User)
async def get_user_by_id(user_id: int, current_user: User = Depends(get_current_user)):
    """Любой авторизованный может смотреть профиль (или добавьте проверку на владельца)"""
    try:
        return await GetUserByIdUseCase().execute(user_id=user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate):
    try:
        result = await CreateUserUseCase().execute(user_data=user_data)
        logger.info(
            "Создан новый пользователь (id=%s, username='%s')",
            result.id, result.username,
        )
        return result
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=e.detail)

@router.delete("/{user_id}", dependencies=[Depends(allow_admin_only)])
async def delete_user(user_id: int):
    """Только админ может удалять"""
    try:
        result = await DeleteUserUseCase().execute(user_id=user_id)
        logger.info("Удалён пользователь (id=%s)", user_id)
        return result
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)