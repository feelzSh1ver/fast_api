from typing import List
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.comment_repository import CommentRepository
from src.schemas.comment import Comment

class GetCommentsUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self) -> List[Comment]:
        with self._database.session() as session:
            comments = self._repo.get_all(session)
            return [Comment.model_validate(c) for c in comments]