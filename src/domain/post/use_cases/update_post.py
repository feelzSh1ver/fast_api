from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.post_repository import PostRepository
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.infrastructure.database.repositories.category_repository import CategoryRepository
from src.infrastructure.database.repositories.location_repository import LocationRepository
from src.schemas.posts import Post, PostUpdate
from src.core.exceptions.database_exceptions import (
    PostNotFoundError as DBPostNotFoundError,
    UserNotFoundError as DBUserNotFoundError,
    CategoryNotFoundError as DBCategoryNotFoundError,
    LocationNotFoundError as DBLocationNotFoundError,
    DatabaseError
)
from src.core.exceptions.domain_exceptions import (
    PostNotFoundError,
    PostAuthorNotFoundError,
    CategoryNotFoundError,
    LocationNotFoundError
)

class UpdatePostUseCase:
    def __init__(self):
        self._database = database
        self._post_repo = PostRepository()
        self._user_repo = UserRepository()
        self._category_repo = CategoryRepository()
        self._location_repo = LocationRepository()

    async def execute(self, post_id: int, post_data: PostUpdate) -> Post:
        try:
            with self._database.session() as session:
                # Проверяем существование поста
                try:
                    self._post_repo.get_by_id(session, post_id)
                except DBPostNotFoundError:
                    raise PostNotFoundError(f"id={post_id}")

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

                # Обновляем пост
                updated_post = self._post_repo.update(session, post_id, post_data)
                return Post.model_validate(updated_post)
        except DatabaseError as e:
            e.detail = f"{e.detail} (operation: update_post, post_id: {post_id})"
            raise