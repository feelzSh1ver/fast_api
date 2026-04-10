from passlib.context import CryptContext
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.users import User, UserUpdate
from src.core.exceptions.database_exceptions import (
    UserNotFoundError as DBUserNotFoundError,
    UserAlreadyExistsError as DBUserAlreadyExistsError
)
from src.core.exceptions.domain_exceptions import (
    UserNotFoundError,
    UserAlreadyExistsError
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def truncate_password(password: str, max_bytes: int = 72) -> str:
    encoded = password.encode('utf-8')
    if len(encoded) <= max_bytes:
        return password
    return encoded[:max_bytes].decode('utf-8', errors='ignore')

class UpdateUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, user_id: int, user_data: UserUpdate) -> User:
        try:
            with self._database.session() as session:
                # Проверяем существование пользователя
                try:
                    self._repo.get_by_id(session, user_id)
                except DBUserNotFoundError:
                    raise UserNotFoundError(f"id={user_id}")

                # Проверка уникальности при изменении username/email
                if user_data.username:
                    existing = self._repo.get_by_username(session, user_data.username)
                    if existing and existing.id != user_id:
                        raise UserAlreadyExistsError("username", user_data.username)
                if user_data.email:
                    existing = self._repo.get_by_email(session, user_data.email)
                    if existing and existing.id != user_id:
                        raise UserAlreadyExistsError("email", user_data.email)

                update_dict = user_data.dict(exclude_unset=True)
                if "password" in update_dict:
                    truncated = truncate_password(update_dict["password"])
                    update_dict["password"] = pwd_context.hash(truncated)

                updated_user = self._repo.update(session, user_id, UserUpdate(**update_dict))
                return User.model_validate(updated_user)
        except DBUserAlreadyExistsError as e:
            if "username" in str(e):
                raise UserAlreadyExistsError("username", user_data.username)
            elif "email" in str(e):
                raise UserAlreadyExistsError("email", user_data.email)
            raise