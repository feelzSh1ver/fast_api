from typing import List
from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.category_repository import CategoryRepository
from src.schemas.category import Category


class GetCategoriesUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Category]:
        try:
            with self._database.session() as session:
                categories = self._repo.get_all(session, skip=skip, limit=limit)
                return [Category.model_validate(c) for c in categories]
        except Exception as e:
            print(f"Ошибка при получении списка категорий: {e}")
            raise


class GetPublishedCategoriesUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Category]:
        try:
            with self._database.session() as session:
                categories = self._repo.get_published(session, skip=skip, limit=limit)
                return [Category.model_validate(c) for c in categories]
        except Exception as e:
            print(f"Ошибка при получении списка опубликованных категорий: {e}")
            raise