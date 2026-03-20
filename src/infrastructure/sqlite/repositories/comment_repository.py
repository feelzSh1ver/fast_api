from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.comment import Comment

class CommentRepository:
    def __init__(self):
        self.model = Comment

    def get_by_id(self, session: Session, comment_id: int) -> Optional[Comment]:
        return session.get(self.model, comment_id)

    def get_by_post(self, session: Session, post_id: int, skip: int = 0, limit: int = 100) -> List[Comment]:
        return session.query(self.model).filter(self.model.post_id == post_id).offset(skip).limit(limit).all()

    def get_by_author(self, session: Session, author_id: int, skip: int = 0, limit: int = 100) -> List[Comment]:
        return session.query(self.model).filter(self.model.author_id == author_id).offset(skip).limit(limit).all()

    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[Comment]:
        return session.query(self.model).offset(skip).limit(limit).all()

    def create(self, session: Session, data: Dict[str, Any]) -> Comment:
        obj = self.model(**data)
        session.add(obj)
        session.flush()
        return obj

    def update(self, session: Session, comment_id: int, data: Dict[str, Any]) -> Optional[Comment]:
        obj = self.get_by_id(session, comment_id)
        if not obj:
            return None
        for field, value in data.items():
            if hasattr(obj, field) and value is not None:
                setattr(obj, field, value)
        return obj

    def delete(self, session: Session, comment_id: int) -> bool:
        obj = self.get_by_id(session, comment_id)
        if obj:
            session.delete(obj)
            return True
        return False