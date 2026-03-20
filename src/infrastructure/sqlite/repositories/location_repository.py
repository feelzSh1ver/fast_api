from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from src.infrastructure.sqlite.models.location import Location

class LocationRepository:
    def __init__(self):
        self.model = Location

    def get_by_id(self, session: Session, location_id: int) -> Optional[Location]:
        return session.get(self.model, location_id)

    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[Location]:
        return session.query(self.model).offset(skip).limit(limit).all()

    def get_published(self, session: Session, skip: int = 0, limit: int = 100) -> List[Location]:
        return session.query(self.model).filter(self.model.is_published == True).offset(skip).limit(limit).all()

    def create(self, session: Session, data: Dict[str, Any]) -> Location:
        obj = self.model(**data)
        session.add(obj)
        session.flush()
        return obj

    def update(self, session: Session, location_id: int, data: Dict[str, Any]) -> Optional[Location]:
        obj = self.get_by_id(session, location_id)
        if not obj:
            return None
        for field, value in data.items():
            if hasattr(obj, field) and value is not None:
                setattr(obj, field, value)
        return obj

    def delete(self, session: Session, location_id: int) -> bool:
        obj = self.get_by_id(session, location_id)
        if obj:
            session.delete(obj)
            return True
        return False