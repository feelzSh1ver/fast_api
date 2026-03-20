from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.post_repository import PostRepository
from src.schemas.posts import Post, PostCreate

class CreatePostUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(self, post_data: PostCreate) -> Post:
        try:
            with self._database.session() as session:
                data = post_data.model_dump()
                post = self._repo.create(session, data)
                session.commit()
                return Post.model_validate(post)
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при создании поста: {e}")
            raise