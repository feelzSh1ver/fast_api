from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.infrastructure.database.models.location import Location
from src.core.exceptions.database_exceptions import (
    LocationNotFoundError, LocationAlreadyExistsError, DatabaseError
)

class LocationRepository:
    def __init__(self):
        self.model = Location

    def get_by_id(self, session: Session, location_id: int) -> Location:
        obj = session.get(self.model, location_id)
        if not obj:
            raise LocationNotFoundError(f"Локация с ID {location_id} не найдена")
        return obj

    def get_by_name(self, session: Session, name: str) -> Optional[Location]:
        return session.query(self.model).filter(self.model.name == name).first()

    def get_all(self, session: Session) -> List[Location]:
        return session.query(self.model).all()

    def create(self, session: Session, location_data) -> Location:
        try:
            data = location_data.dict()
            obj = self.model(**data)
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "UNIQUE constraint failed" in str(e):
                raise LocationAlreadyExistsError(data.get('name', ''))
            raise DatabaseError("Ошибка целостности данных при создании локации")

    def update(self, session: Session, location_id: int, location_data) -> Location:
        obj = self.get_by_id(session, location_id)
        update_dict = location_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(obj, key, value)
        try:
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "UNIQUE constraint failed" in str(e):
                raise LocationAlreadyExistsError(update_dict.get('name', ''))
            raise DatabaseError("Ошибка целостности данных при обновлении локации")

    def delete(self, session: Session, location_id: int) -> bool:
        obj = self.get_by_id(session, location_id)
        session.delete(obj)
        session.commit()
        return True