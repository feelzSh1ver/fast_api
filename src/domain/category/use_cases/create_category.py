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
                existing_slug = self._repo.get_by_slug(session, category_data.slug)
                if existing_slug:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Категория со слагом '{category_data.slug}' уже существует"
                    )

                data = category_data.model_dump()
                new_category = self._repo.create(session, data)

                session.commit()

                return Category.model_validate(new_category)

        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при создании категории: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Внутренняя ошибка сервера при создании категории"
            )