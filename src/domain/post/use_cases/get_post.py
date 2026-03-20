from typing import List
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.post_repository import PostRepository
from src.schemas.posts import Post

class GetPostsUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Post]:
        try:
            with self._database.session() as session:
                posts = self._repo.get_all(session, skip=skip, limit=limit)
                return [Post.model_validate(p) for p in posts]
        except Exception as e:
            print(f"Ошибка при получении списка постов: {e}")
            raise

class GetPublishedPostsUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Post]:
        try:
            with self._database.session() as session:
                posts = self._repo.get_published(session, skip=skip, limit=limit)
                return [Post.model_validate(p) for p in posts]
        except Exception as e:
            print(f"Ошибка при получении списка опубликованных постов: {e}")
            raise