from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.users import User, UserUpdate


class UpdateUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, user_id: int, user_data: UserUpdate) -> User:
        try:
            with self._database.session() as session:
                existing = self._repo.get_by_id(session, user_id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Пользователь с id {user_id} не найден"
                    )

                if user_data.email and user_data.email != existing.email:
                    email_exists = self._repo.get_by_email(session, user_data.email)
                    if email_exists:
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Пользователь с email '{user_data.email}' уже существует"
                        )

                if user_data.username and user_data.username != existing.username:
                    username_exists = self._repo.get_by_username(session, user_data.username)
                    if username_exists:
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Пользователь с именем '{user_data.username}' уже существует"
                        )

                update_dict = user_data.model_dump(exclude_unset=True)

                user = self._repo.update(session, user_id, update_dict)

                session.commit()

                return User.model_validate(user)

        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при обновлении пользователя: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Внутренняя ошибка сервера при обновлении пользователя"
            )