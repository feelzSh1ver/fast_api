from pydantic import BaseModel, Field, validator, root_validator
from datetime import datetime
from typing import Optional, List
from src.core.config import settings

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=256)
    text: str = Field(..., min_length=1)
    pub_date: datetime

    @validator('title')
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Заголовок поста не может быть пустым')
        return v

    @validator('text')
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Содержание поста не может быть пустым')
        return v

class PostCreate(PostBase):
    category_id: Optional[int] = None
    location_id: Optional[int] = None

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=256)
    text: Optional[str] = Field(None, min_length=1)
    pub_date: Optional[datetime] = None
    category_id: Optional[int] = None
    location_id: Optional[int] = None

    @validator('title')
    def title_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Заголовок поста не может быть пустым')
        return v

    @validator('text')
    def text_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Содержание поста не может быть пустым')
        return v

class Post(PostBase):
    id: int
    author_id: int
    category_id: Optional[int] = None
    location_id: Optional[int] = None
    images: List[str] = []

    class Config:
        from_attributes = True

    # ЖЕЛЕЗОБЕТОННЫЙ СПОСОБ: Перехватываем объект на входе
    @root_validator(pre=True)
    def extract_images_property(cls, values):
        # Если пришел ORM объект (SQLAlchemy модель)
        if hasattr(values, "images"):
            # Явно забираем массив из нашего виртуального @property на модели
            orm_images = values.images
            
            # Превращаем объект в словарь, чтобы Pydantic v1/v2 не ругался
            data = {c.key: getattr(values, c.key) for c in values.__table__.columns}
            # Вручную прокидываем массив картинок во множественном числе
            data["images"] = orm_images
            return data
            
        # Если данные уже пришли в виде словаря (dict)
        elif isinstance(values, dict):
            # Проверяем, вдруг в словаре есть только старое поле 'image' (строка)
            if "images" not in values or not values["images"]:
                raw_image_str = values.get("image")
                if raw_image_str:
                    values["images"] = [img.strip() for img in raw_image_str.split(",") if img.strip()]
                else:
                    values["images"] = []
        return values

    # Превращаем относительные пути в полноценные ссылки для фронтенда
    @validator('images', each_item=True)
    def format_image_url(cls, v: str) -> str:
        if v and not v.startswith("http"):
            path = v if v.startswith("media/") else f"media/{v}"
            base_url = getattr(settings, "BASE_URL", "http://127.0.0.1:8000").rstrip("/")
            return f"{base_url}/{path}"
        return v