from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.infrastructure.database.models.category import Category
from src.core.exceptions.database_exceptions import (
    CategoryNotFoundError, CategoryAlreadyExistsError, DatabaseError
)

class CategoryRepository:
    def __init__(self):
        self.model = Category

    def get_by_id(self, session: Session, category_id: int) -> Category:
        obj = session.get(self.model, category_id)
        if not obj:
            raise CategoryNotFoundError(f"Категория с ID {category_id} не найдена")
        return obj

    def get_by_slug(self, session: Session, slug: str) -> Optional[Category]:
        return session.query(self.model).filter(self.model.slug == slug).first()

    def get_all(self, session: Session) -> List[Category]:
        return session.query(self.model).all()

    def create(self, session: Session, category_data) -> Category:
        try:
            data = category_data.dict()
            obj = self.model(**data)
            session.add(obj)
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "UNIQUE constraint failed" in str(e):
                raise CategoryAlreadyExistsError("slug", data.get('slug', ''))
            raise DatabaseError("Ошибка целостности данных при создании категории")

    def update(self, session: Session, category_id: int, category_data) -> Category:
        obj = self.get_by_id(session, category_id)
        update_dict = category_data.dict(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(obj, key, value)
        try:
            session.commit()
            session.refresh(obj)
            return obj
        except IntegrityError as e:
            session.rollback()
            if "UNIQUE constraint failed" in str(e):
                raise CategoryAlreadyExistsError("slug", update_dict.get('slug', ''))
            raise DatabaseError("Ошибка целостности данных при обновлении категории")

    def delete(self, session: Session, category_id: int) -> bool:
        obj = self.get_by_id(session, category_id)
        session.delete(obj)
        session.commit()
        return True