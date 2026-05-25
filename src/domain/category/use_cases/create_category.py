from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.category_repository import CategoryRepository
from src.schemas.category import Category, CategoryCreate
from src.core.exceptions.database_exceptions import CategoryAlreadyExistsError as DBCategoryAlreadyExistsError
from src.core.exceptions.domain_exceptions import CategoryAlreadyExistsError

class CreateCategoryUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, category_data: CategoryCreate) -> Category:
        try:
            with self._database.session() as session:
                # Проверяем уникальность slug (теперь category_data.slug существует)
                existing = self._repo.get_by_slug(session, category_data.slug)
                if existing:
                    raise CategoryAlreadyExistsError("slug", category_data.slug)

                new_category = self._repo.create(session, category_data)
                return Category.model_validate(new_category)
        except DBCategoryAlreadyExistsError as e:
            raise CategoryAlreadyExistsError("slug", category_data.slug) from e