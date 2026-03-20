from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.comment_repository import CommentRepository
from src.schemas.comment import Comment, CommentUpdate

class UpdateCommentUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self, comment_id: int, comment_data: CommentUpdate) -> Comment:
        try:
            with self._database.session() as session:
                existing = self._repo.get_by_id(session, comment_id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Комментарий с id {comment_id} не найден"
                    )
                
                
                update_data = comment_data.model_dump(exclude_unset=True)
                comment = self._repo.update(session, comment_id, update_data)
                session.commit()
                
                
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
            print(f"Ошибка при обновлении комментария: {e}")
            raise