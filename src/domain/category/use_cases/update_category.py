from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.category_repository import CategoryRepository
from src.schemas.category import CategoryUpdate, Category as CategorySchema

class UpdateCategoryUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, category_id: int, category_data: CategoryUpdate) -> CategorySchema:
        with self._database.session() as session:
            existing = self._repo.get_by_id(session, category_id)
            if not existing:
                raise ValueError(f"Категория с ID {category_id} не найдена")
            
        
            if category_data.slug and category_data.slug != existing.slug:
                slug_exists = self._repo.get_by_slug(session, category_data.slug)
                if slug_exists:
                    raise ValueError(f"Категория со slug '{category_data.slug}' уже существует")
            

            update_data = category_data.model_dump(exclude_unset=True)  

            

            category = self._repo.update(session, category_id, update_data)
            
        return CategorySchema.model_validate(category)