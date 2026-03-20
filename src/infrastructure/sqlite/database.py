from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

SQLALCHEMY_DATABASE_URL = "sqlite:///C:/Users/iiris/OneDrive/Desktop/FastApi-main/db.sqlite3"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class Database:
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal

    @contextmanager
    def session(self):
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


from src.infrastructure.sqlite.models.category import Category
from src.infrastructure.sqlite.models.user import User
from src.infrastructure.sqlite.models.post import Post
from src.infrastructure.sqlite.models.location import Location
from src.infrastructure.sqlite.models.comment import Comment
Base.metadata.create_all(bind=engine)

database = Database()