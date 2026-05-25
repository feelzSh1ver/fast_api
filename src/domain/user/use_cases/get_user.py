from typing import List
from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.schemas.users import User

class GetUsersUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self) -> List[User]:
        with self._database.session() as session:
            users = self._repo.get_all(session)
            return [User.model_validate(u) for u in users]