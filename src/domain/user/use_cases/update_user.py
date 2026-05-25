from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.schemas.users import User, UserUpdate
from src.core.exceptions.database_exceptions import (
    UserNotFoundError as DBUserNotFoundError,
    UserAlreadyExistsError as DBUserAlreadyExistsError
)
from src.core.exceptions.domain_exceptions import (
    UserNotFoundError,
    UserAlreadyExistsError
)
from src.core.security import hash_password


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
                    update_dict["password"] = hash_password(update_dict["password"])

                updated_user = self._repo.update(session, user_id, UserUpdate(**update_dict))
                return User.model_validate(updated_user)
        except DBUserAlreadyExistsError as e:
            if "username" in str(e):
                raise UserAlreadyExistsError("username", user_data.username)
            elif "email" in str(e):
                raise UserAlreadyExistsError("email", user_data.email)
            raise