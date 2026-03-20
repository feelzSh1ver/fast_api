from fastapi import APIRouter, status
from typing import List

from src.schemas.category import Category, CategoryCreate, CategoryUpdate
from src.domain.category.use_cases.get_category_by_id import GetCategoryByIdUseCase
from src.domain.category.use_cases.get_category import GetCategoriesUseCase, GetPublishedCategoriesUseCase
from src.domain.category.use_cases.create_category import CreateCategoryUseCase
from src.domain.category.use_cases.update_category import UpdateCategoryUseCase
from src.domain.category.use_cases.delete_category import DeleteCategoryUseCase

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("/", response_model=List[Category], status_code=status.HTTP_200_OK)
async def get_categories(skip: int = 0, limit: int = 100):
    use_case = GetCategoriesUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/published/", response_model=List[Category], status_code=status.HTTP_200_OK)
async def get_published_categories(skip: int = 0, limit: int = 100):
    use_case = GetPublishedCategoriesUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{category_id}", response_model=Category, status_code=status.HTTP_200_OK)
async def get_category(category_id: int):
    use_case = GetCategoryByIdUseCase()
    return await use_case.execute(category_id=category_id)


@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(category: CategoryCreate):
    use_case = CreateCategoryUseCase()
    return await use_case.execute(category_data=category)


@router.put("/{category_id}", response_model=Category, status_code=status.HTTP_200_OK)
async def update_category(category_id: int, category: CategoryUpdate):
    use_case = UpdateCategoryUseCase()
    return await use_case.execute(category_id=category_id, category_data=category)


@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
async def delete_category(category_id: int):
    use_case = DeleteCategoryUseCase()
    return await use_case.execute(category_id=category_id)