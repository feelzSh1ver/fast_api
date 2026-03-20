from typing import List
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.comment_repository import CommentRepository
from src.schemas.comment import Comment

class GetCommentsUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Comment]:
        try:
            with self._database.session() as session:
                comments = self._repo.get_all(session, skip=skip, limit=limit)
                result = []
                for comment in comments:
                    comment_dict = {
                        'id': comment.id,
                        'text': comment.text,
                        'author_id': comment.author_id,
                        'post_id': comment.post_id,
                        'created_at': comment.created_at,
                        'is_published': getattr(comment, 'is_published', True)
                    }
                    result.append(Comment.model_validate(comment_dict))
                return result
        except Exception as e:
            print(f"Ошибка при получении списка комментариев: {e}")
            raise