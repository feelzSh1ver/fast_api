from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.post import Post

class PostRepository:
    def __init__(self):
        self.model = Post

    def get_by_id(self, session: Session, post_id: int) -> Optional[Post]:
        return session.get(self.model, post_id)

    def get_by_author(self, session: Session, author_id: int, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).filter(self.model.author_id == author_id).offset(skip).limit(limit).all()

    def get_by_category(self, session: Session, category_id: int, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).filter(self.model.category_id == category_id).offset(skip).limit(limit).all()

    def get_by_location(self, session: Session, location_id: int, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).filter(self.model.location_id == location_id).offset(skip).limit(limit).all()

    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).offset(skip).limit(limit).all()

    def get_published(self, session: Session, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).filter(self.model.is_published == True).offset(skip).limit(limit).all()

    def search(self, session: Session, query: str, skip: int = 0, limit: int = 100) -> List[Post]:
        return session.query(self.model).filter(
            self.model.title.contains(query) | self.model.text.contains(query)
        ).offset(skip).limit(limit).all()

    def create(self, session: Session, data: Dict[str, Any]) -> Post:
        obj = self.model(**data)
        session.add(obj)
        session.flush()
        return obj

    def update(self, session: Session, post_id: int, data: Dict[str, Any]) -> Optional[Post]:
        obj = self.get_by_id(session, post_id)
        if not obj:
            return None
        for field, value in data.items():
            if hasattr(obj, field) and value is not None:
                setattr(obj, field, value)
        return obj

    def delete(self, session: Session, post_id: int) -> bool:
        obj = self.get_by_id(session, post_id)
        if obj:
            session.delete(obj)
            return True
        return False