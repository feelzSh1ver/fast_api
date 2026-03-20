from typing import Optional
from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.comment_repository import CommentRepository
from src.schemas.comment import Comment

class GetCommentByIdUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self, comment_id: int) -> Optional[Comment]:
        try:
            with self._database.session() as session:
                comment = self._repo.get_by_id(session, comment_id)
                if not comment:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Комментарий с id {comment_id} не найден"
                    )
                
                comment_dict = {
                    'id': comment.id,
                    'text': comment.text,
                    'author_id': comment.author_id,
                    'post_id': comment.post_id,
                    'created_at': comment.created_at,
                    'is_published': getattr(comment, 'is_published', True)
                }
                return Comment.model_validate(comment_dict)
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при получении комментария: {e}")
            raise