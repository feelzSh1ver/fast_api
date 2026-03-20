# src/domain/comment/use_cases/create_comment.py
from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.comment_repository import CommentRepository
from src.schemas.comment import Comment, CommentCreate

class CreateCommentUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self, comment_data: CommentCreate) -> Comment:
        try:
            with self._database.session() as session:
                data = comment_data.model_dump()
                comment = self._repo.create(session, data)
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
            print(f"Ошибка при создании комментария: {e}")
            raise