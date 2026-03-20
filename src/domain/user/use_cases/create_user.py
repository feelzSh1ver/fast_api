from fastapi import HTTPException, status
from datetime import datetime
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.users import User, UserCreate

class CreateUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, user_data: UserCreate) -> User:
        try:
            with self._database.session() as session:
                # Проверяем уникальность username и email
                existing = self._repo.get_by_username(session, user_data.username)
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Пользователь с именем '{user_data.username}' уже существует"
                    )
                existing = self._repo.get_by_email(session, user_data.email)
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Пользователь с email '{user_data.email}' уже существует"
                    )

                # Создаём словарь с данными из запроса + значения по умолчанию
                create_data = user_data.model_dump()
                create_data.update({
                    "last_login": None,
                    "is_superuser": False,
                    "is_staff": False,
                    "is_active": True,
                    "date_joined": datetime.now(),
                    "first_name": user_data.first_name or "",
                    "last_name": user_data.last_name or "",
                })

                user = self._repo.create(session, create_data)
                session.commit()
                return User.model_validate(user)
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при создании пользователя: {e}")
            raise