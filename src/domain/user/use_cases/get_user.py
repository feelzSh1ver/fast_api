from typing import List
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.users import User

class GetUsersUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, skip: int = 0, limit: int = 100) -> List[User]:
        try:
            with self._database.session() as session:
                users = self._repo.get_all(session, skip=skip, limit=limit)
                return [User.model_validate(u) for u in users]
        except Exception as e:
            print(f"Ошибка при получении списка пользователей: {e}")
            raise