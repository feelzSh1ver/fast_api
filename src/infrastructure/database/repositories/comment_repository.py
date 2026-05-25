from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.infrastructure.database.models.comment import Comment
from src.core.exceptions.database_exceptions import (
    CommentNotFoundError, DatabaseError
)

class CommentRepository:
    def __init__(self):
        self.model = Comment

    def get_by_id(self, session: Session, comment_id: int) -> Comment:
        obj = session.get(self.model, comment_id)
        if not obj:
            raise CommentNotFoundError(f"Комментарий с ID {comment_id} не найден")
        return obj

    def get_all(self, session: Session) -> List[Comment]:
        return session.query(self.model).all()

    def create(self, session: Session, comment_data, author_id: int = None) -> Comment:
        try:
            data = comment_data.dict()
            if author_id is not None:
                data['author_id'] = author_id
            obj = self.model(**data)
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            raise DatabaseError("Ошибка целостности данных при создании комментария")

    def update(self, session: Session, comment_id: int, comment_data) -> Comment:
        obj = self.get_by_id(session, comment_id)
        update_dict = comment_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(obj, key, value)
        try:
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            raise DatabaseError("Ошибка целостности данных при обновлении комментария")

    def delete(self, session: Session, comment_id: int) -> bool:
        obj = self.get_by_id(session, comment_id)
        session.delete(obj)
        session.commit()
        return True