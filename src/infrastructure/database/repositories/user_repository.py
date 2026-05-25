from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.infrastructure.database.models.user import User
from src.core.exceptions.database_exceptions import (
    UserNotFoundError, UserAlreadyExistsError, DatabaseError
)

class UserRepository:
    def __init__(self):
        self.model = User

    def get_by_id(self, session: Session, user_id: int) -> User:
        obj = session.get(self.model, user_id)
        if not obj:
            raise UserNotFoundError(f"Пользователь с ID {user_id} не найден")
        return obj

    def get_by_username(self, session: Session, username: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.username == username).first()

    def get_by_email(self, session: Session, email: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.email == email).first()

    def get_all(self, session: Session) -> List[User]:
        return session.query(self.model).all()

    def create(self, session: Session, user_data: dict) -> User:
        try:
            # Устанавливаем значения по умолчанию для обязательных полей
            if 'date_joined' not in user_data:
                user_data['date_joined'] = datetime.now()
            if 'is_superuser' not in user_data:
                user_data['is_superuser'] = False
            if 'is_staff' not in user_data:
                user_data['is_staff'] = False
            if 'is_active' not in user_data:
                user_data['is_active'] = True

            obj = self.model(**user_data)
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "username" in str(e):
                raise UserAlreadyExistsError("username", user_data.get('username', ''))
            elif "email" in str(e):
                raise UserAlreadyExistsError("email", user_data.get('email', ''))
            raise DatabaseError("Ошибка целостности данных при создании пользователя")

    def update(self, session: Session, user_id: int, user_data) -> User:
        obj = self.get_by_id(session, user_id)
        update_dict = user_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(obj, key, value)
        try:
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "username" in str(e):
                raise UserAlreadyExistsError("username", update_dict.get('username', ''))
            elif "email" in str(e):
                raise UserAlreadyExistsError("email", update_dict.get('email', ''))
            raise DatabaseError("Ошибка целостности данных при обновлении пользователя")

    def delete(self, session: Session, user_id: int) -> bool:
        obj = self.get_by_id(session, user_id)
        session.delete(obj)
        session.commit()
        return True