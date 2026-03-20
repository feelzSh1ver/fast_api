from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from src.infrastructure.sqlite.database import Base

class Post(Base):
    __tablename__ = "blog_post"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    pub_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    image: Mapped[str | None] = mapped_column(String, nullable=True)
    author_id: Mapped[int] = mapped_column(Integer, ForeignKey("auth_user.id", ondelete="CASCADE"), nullable=False)
    location_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("blog_location.id", ondelete="SET NULL"), nullable=True)
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("blog_category.id", ondelete="CASCADE"), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


    def __repr__(self):
        return f"<Post(id={self.id}, title='{self.title}')>"