from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.core.security import verify_password, create_access_token
from src.core.exceptions.domain_exceptions import AuthenticationError


class AuthenticateUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, username: str, password: str) -> dict:
        with self._database.session() as session:
            user = self._repo.get_by_username(session, username)

            if not user:
                raise AuthenticationError("Неверные учетные данные")

            if not verify_password(password, user.password):
                raise AuthenticationError("Неверные учетные данные")

            # Включаем роль в токен для быстрой проверки на стороне API
            access_token = create_access_token(
                data={
                    "sub": str(user.id),
                    "username": user.username,
                    "is_superuser": user.is_superuser
                }
            )

            return {
                "user": user,
                "access_token": access_token
            }