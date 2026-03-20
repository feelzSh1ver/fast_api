from fastapi import APIRouter, status
from typing import List

from src.schemas.users import User, UserCreate, UserUpdate
from src.domain.user.use_cases.get_user_by_id import GetUserByIdUseCase
from src.domain.user.use_cases.get_user import GetUsersUseCase
from src.domain.user.use_cases.create_user import CreateUserUseCase
from src.domain.user.use_cases.update_user import UpdateUserUseCase
from src.domain.user.use_cases.delete_user import DeleteUserUseCase

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[User], status_code=status.HTTP_200_OK)
async def get_users(skip: int = 0, limit: int = 100):
    use_case = GetUsersUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
async def get_user(user_id: int):
    use_case = GetUserByIdUseCase()
    return await use_case.execute(user_id=user_id)


@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    use_case = CreateUserUseCase()
    return await use_case.execute(user_data=user)


@router.put("/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
async def update_user(user_id: int, user: UserUpdate):
    use_case = UpdateUserUseCase()
    return await use_case.execute(user_id=user_id, user_data=user)


@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
async def delete_user(user_id: int):
    use_case = DeleteUserUseCase()
    return await use_case.execute(user_id=user_id)