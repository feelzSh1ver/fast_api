from typing import List
from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.category_repository import CategoryRepository
from src.schemas.category import Category

class GetCategoriesUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self) -> List[Category]:
        with self._database.session() as session:
            categories = self._repo.get_all(session)
            return [Category.model_validate(c) for c in categories]