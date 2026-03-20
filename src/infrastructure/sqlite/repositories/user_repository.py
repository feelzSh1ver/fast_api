from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.user import User

class UserRepository:
    def __init__(self):
        self.model = User

    def get_by_id(self, session: Session, user_id: int) -> Optional[User]:
        return session.get(self.model, user_id)

    def get_by_email(self, session: Session, email: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.email == email).first()

    def get_by_username(self, session: Session, username: str) -> Optional[User]:
        return session.query(self.model).filter(self.model.username == username).first()

    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[User]:
        return session.query(self.model).offset(skip).limit(limit).all()

    def create(self, session: Session, user_data: Dict[str, Any]) -> User:
        user = self.model(**user_data)
        session.add(user)
        session.flush()
        return user

    def update(self, session: Session, user_id: int, update_data: Dict[str, Any]) -> Optional[User]:
        user = self.get_by_id(session, user_id)
        if not user:
            return None

        for field, value in update_data.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)

        return user

    def delete(self, session: Session, user_id: int) -> bool:
        user = self.get_by_id(session, user_id)
        if user:
            session.delete(user)
            return True
        return False