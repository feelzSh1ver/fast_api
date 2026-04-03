from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.category_repository import CategoryRepository
from src.schemas.category import CategoryUpdate, Category as CategorySchema


class UpdateCategoryUseCase:
    def __init__(self):
        self._database = database
        self._repo = CategoryRepository()

    async def execute(self, category_id: int, category_data: CategoryUpdate) -> CategorySchema:
        try:
            with self._database.session() as session:
                existing = self._repo.get_by_id(session, category_id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Категория с ID {category_id} не найдена"
                    )

                if category_data.slug and category_data.slug != existing.slug:
                    slug_exists = self._repo.get_by_slug(session, category_data.slug)
                    if slug_exists:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Категория со слагом '{category_data.slug}' уже существует"
                        )

                update_data = category_data.model_dump(exclude_unset=True)
                category = self._repo.update(session, category_id, update_data)

                session.commit()

                return CategorySchema.model_validate(category)

        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при обновлении категории: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Внутренняя ошибка сервера при обновлении категории"
            )