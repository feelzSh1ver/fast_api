from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.post_repository import PostRepository
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.infrastructure.database.repositories.category_repository import CategoryRepository
from src.infrastructure.database.repositories.location_repository import LocationRepository
from src.schemas.posts import Post, PostCreate
from src.core.exceptions.database_exceptions import (
    DatabaseError, UserNotFoundError as DBUserNotFoundError,
    CategoryNotFoundError as DBCategoryNotFoundError,
    LocationNotFoundError as DBLocationNotFoundError
)
from src.core.exceptions.domain_exceptions import (
    PostAuthorNotFoundError, CategoryNotFoundError, LocationNotFoundError
)

class CreatePostUseCase:
    def __init__(self):
        self._database = database
        self._post_repo = PostRepository()
        self._user_repo = UserRepository()
        self._category_repo = CategoryRepository()
        self._location_repo = LocationRepository()

    async def execute(self, post_data: PostCreate, author_id: int) -> Post:
        try:
            with self._database.session() as session:
                # Проверяем существование автора
                try:
                    self._user_repo.get_by_id(session, author_id)
                except DBUserNotFoundError:
                    raise PostAuthorNotFoundError(author_id)

                if post_data.category_id is not None:
                    try:
                        self._category_repo.get_by_id(session, post_data.category_id)
                    except DBCategoryNotFoundError:
                        raise CategoryNotFoundError(f"ID {post_data.category_id}")

                if post_data.location_id is not None:
                    try:
                        self._location_repo.get_by_id(session, post_data.location_id)
                    except DBLocationNotFoundError:
                        raise LocationNotFoundError(f"ID {post_data.location_id}")

                # Создаём пост
                new_post = self._post_repo.create(session, post_data, author_id=author_id)
                return Post.model_validate(new_post)
        except DatabaseError as e:
            # Обогащаем контекстом и пробрасываем дальше
            e.detail = f"{e.detail} (operation: create_post, author_id: {author_id})"
            raise