from fastapi import HTTPException, status
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository

class DeleteUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, user_id: int) -> dict:
        try:
            with self._database.session() as session:
                existing = self._repo.get_by_id(session, user_id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Пользователь с id {user_id} не найден"
                    )
                
                self._repo.delete(session, user_id)
                session.commit()
                return {"message": f"Пользователь с id {user_id} успешно удален"}
        except HTTPException:
            raise
        except Exception as e:
            print(f"Ошибка при удалении пользователя: {e}")
            raise