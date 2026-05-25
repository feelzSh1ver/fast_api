from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.category_repository import CategoryRepository
from src.schemas.category import Category, CategoryUpdate
from src.core.exceptions.database_exceptions import (
    CategoryNotFoundError as DBCategoryNotFoundError,
    CategoryAlreadyExistsError as DBCategoryAlreadyExistsError
)
from src.core.exceptions.domain_exceptions import (
    CategoryNotFoundError,
    CategoryAlreadyExistsError
)

class UpdateCategoryUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, category_id: int, category_data: CategoryUpdate) -> Category:
        try:
            with self._database.session() as session:
                try:
                    existing_category = self._repo.get_by_id(session, category_id)
                except DBCategoryNotFoundError:
                    raise CategoryNotFoundError(f"id={category_id}")

                # Если slug изменён, проверяем уникальность
                if category_data.slug is not None and category_data.slug != existing_category.slug:
                    same_slug = self._repo.get_by_slug(session, category_data.slug)
                    if same_slug:
                        raise CategoryAlreadyExistsError("slug", category_data.slug)

                updated_category = self._repo.update(session, category_id, category_data)
                return Category.model_validate(updated_category)
        except DBCategoryAlreadyExistsError as e:
            raise CategoryAlreadyExistsError("slug", category_data.slug) from e