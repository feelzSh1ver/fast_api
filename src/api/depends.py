from sqlalchemy.orm import Session
from fastapi import Depends

from src.infrastructure.database.database import get_db
from src.domain.category.use_cases.create_category import CreateCategoryUseCase
from src.domain.category.use_cases.delete_category import DeleteCategoryUseCase
from src.domain.category.use_cases.get_category import GetCategoriesUseCase, GetPublishedCategoriesUseCase
from src.domain.category.use_cases.get_category_by_id import GetCategoryByIdUseCase
from src.domain.category.use_cases.update_category import UpdateCategoryUseCase



def get_create_category_use_case(db: Session = Depends(get_db)) -> CreateCategoryUseCase:
    return CreateCategoryUseCase(db)


def get_delete_category_use_case(db: Session = Depends(get_db)) -> DeleteCategoryUseCase:
    return DeleteCategoryUseCase(db)


def get_categories_use_case(db: Session = Depends(get_db)) -> GetCategoriesUseCase:
    return GetCategoriesUseCase(db)


def get_published_categories_use_case(db: Session = Depends(get_db)) -> GetPublishedCategoriesUseCase:
    return GetPublishedCategoriesUseCase(db)


def get_category_by_id_use_case(db: Session = Depends(get_db)) -> GetCategoryByIdUseCase:
    return GetCategoryByIdUseCase(db)


def get_update_category_use_case(db: Session = Depends(get_db)) -> UpdateCategoryUseCase:
    return UpdateCategoryUseCase(db)