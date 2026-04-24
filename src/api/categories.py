from fastapi import APIRouter, status, HTTPException, Depends
from src.schemas.category import Category, CategoryCreate, CategoryUpdate
from src.schemas.users import User
from src.domain.category.use_cases.get_category import GetCategoriesUseCase
from src.domain.category.use_cases.get_category_by_id import GetCategoryByIdUseCase
from src.domain.category.use_cases.create_category import CreateCategoryUseCase
from src.domain.category.use_cases.update_category import UpdateCategoryUseCase
from src.domain.category.use_cases.delete_category import DeleteCategoryUseCase
from src.core.exceptions.domain_exceptions import (
    CategoryNotFoundError, CategoryAlreadyExistsError
)
from src.api.auth_dependencies import get_current_user

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("/", response_model=list[Category])
async def get_categories():
    return await GetCategoriesUseCase().execute()

@router.get("/{category_id}", response_model=Category)
async def get_category_by_id(category_id: int):
    try:
        return await GetCategoryByIdUseCase().execute(category_id=category_id)
    except CategoryNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await CreateCategoryUseCase().execute(category_data=category_data)
    except CategoryAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=e.detail)

@router.put("/{category_id}", response_model=Category)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await UpdateCategoryUseCase().execute(category_id=category_id, category_data=category_data)
    except CategoryNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except CategoryAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=e.detail)

@router.delete("/{category_id}")
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        return await DeleteCategoryUseCase().execute(category_id=category_id)
    except CategoryNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
