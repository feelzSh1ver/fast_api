from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.post_repository import PostRepository
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.posts import Post, PostUpdate
from src.core.exceptions.database_exceptions import (
    PostNotFoundError as DBPostNotFoundError,
    UserNotFoundError as DBUserNotFoundError,
    DatabaseError
)
from src.core.exceptions.domain_exceptions import (
    PostNotFoundError,
    PostAuthorNotFoundError
)

class UpdatePostUseCase:
    def __init__(self):
        self._database = database
        self._post_repo = PostRepository()
        self._user_repo = UserRepository()

    async def execute(self, post_id: int, post_data: PostUpdate) -> Post:
        try:
            with self._database.session() as session:
                # Проверяем существование поста
                try:
                    self._post_repo.get_by_id(session, post_id)
                except DBPostNotFoundError:
                    raise PostNotFoundError(f"id={post_id}")

                # Если передан новый автор, проверяем его существование
                if post_data.author_id is not None:
                    try:
                        self._user_repo.get_by_id(session, post_data.author_id)
                    except DBUserNotFoundError:
                        raise PostAuthorNotFoundError(post_data.author_id)

                # Обновляем пост
                updated_post = self._post_repo.update(session, post_id, post_data)
                return Post.model_validate(updated_post)
        except DatabaseError as e:
            e.detail = f"{e.detail} (operation: update_post, post_id: {post_id})"
            raise