from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.category_repository import CategoryRepository
from src.schemas.category import Category, CategoryCreate

class CreateCategoryUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, category_data: CategoryCreate) -> Category:
        try:
            with self._database.session() as session:
                data = category_data.model_dump()
                category = self._repo.create(session, data) 
                session.commit()
                
                category_dict = {
                    'id': category.id,
                    'name': category.name,
                    'created_at': category.created_at,
                    'is_published': getattr(category, 'is_published', True),
                }
                
                if hasattr(category, 'description') and category.description is not None:
                    category_dict['description'] = category.description
                if hasattr(category, 'updated_at') and category.updated_at is not None:
                    category_dict['updated_at'] = category.updated_at
                
                return Category.model_validate(category_dict)
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при создании категории: {e}")
            raise