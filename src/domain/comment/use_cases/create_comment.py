from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.comment_repository import CommentRepository
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.infrastructure.database.repositories.post_repository import PostRepository
from src.schemas.comment import Comment, CommentCreate
from src.core.exceptions.database_exceptions import (
    UserNotFoundError as DBUserNotFoundError,
    PostNotFoundError as DBPostNotFoundError,
    DatabaseError
)
from src.core.exceptions.domain_exceptions import (
    PostAuthorNotFoundError,
    PostNotFoundError
)

class CreateCommentUseCase:
    def __init__(self):
        self._database = database
        self._comment_repo = CommentRepository()
        self._user_repo = UserRepository()
        self._post_repo = PostRepository()

    async def execute(self, comment_data: CommentCreate, author_id: int) -> Comment:
        try:
            with self._database.session() as session:
                # Проверяем существование автора
                try:
                    self._user_repo.get_by_id(session, author_id)
                except DBUserNotFoundError:
                    raise PostAuthorNotFoundError(author_id)

                # Проверяем существование поста
                try:
                    self._post_repo.get_by_id(session, comment_data.post_id)
                except DBPostNotFoundError:
                    raise PostNotFoundError(f"id={comment_data.post_id}")

                # Создаём комментарий
                new_comment = self._comment_repo.create(session, comment_data, author_id=author_id)
                return Comment.model_validate(new_comment)

        except DatabaseError as e:
            # Обогащаем контекстом и пробрасываем дальше
            e.detail = f"{e.detail} (operation: create_comment, author_id: {author_id}, post_id: {comment_data.post_id})"
            raise