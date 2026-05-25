from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from src.infrastructure.database.database import Base

class Post(Base):
    __tablename__ = "blog_post"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    pub_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # Оставляем оригинальное имя и тип как в вашей текущей БД
    image: Mapped[str | None] = mapped_column(String, nullable=True)
    
    author_id: Mapped[int] = mapped_column(Integer, ForeignKey("auth_user.id", ondelete="CASCADE"), nullable=False)
    location_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("blog_location.id", ondelete="SET NULL"), nullable=True)
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("blog_category.id", ondelete="CASCADE"), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Виртуальное свойство "images", которое превращает строку с запятыми в полноценный список для Python
    @property
    def images(self) -> list[str]:
        if not self.image:
            return []
        return [img.strip() for img in self.image.split(",") if img.strip()]

    @images.setter
    def images(self, value: list[str]):
        if not value:
            self.image = None
        else:
            self.image = ",".join(value)

    def __repr__(self):
        return f"<Post(id={self.id}, title='{self.title}')>"