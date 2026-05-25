from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.infrastructure.database.models.post import Post
from src.core.exceptions.database_exceptions import (
    PostNotFoundError, DatabaseError
)

class PostRepository:
    def __init__(self):
        self.model = Post

    def get_by_id(self, session: Session, post_id: int) -> Post:
        obj = session.get(self.model, post_id)
        if not obj:
            raise PostNotFoundError(f"Пост с ID {post_id} не найден")
        return obj

    def get_all(self, session: Session) -> List[Post]:
        return session.query(self.model).all()

    def create(self, session: Session, post_data, author_id: int = None) -> Post:
        try:
            data = post_data.dict()
            if author_id is not None:
                data['author_id'] = author_id
                
            obj = self.model(**data)
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            raise DatabaseError(f"Ошибка целостности данных при создании поста: {str(e)}")

    def update(self, session: Session, post_id: int, post_data) -> Post:
        obj = self.get_by_id(session, post_id)
        update_dict = post_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(obj, key, value)
        try:
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            raise DatabaseError("Ошибка целостности данных при обновлении поста")

    def delete(self, session: Session, post_id: int) -> bool:
        obj = self.get_by_id(session, post_id)
        session.delete(obj)
        session.commit()
        return True