from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class PostBase(BaseModel):
    title: str = Field(max_length=256)
    text: str
    pub_date: datetime
    author_id: int
    location_id: Optional[int] = None
    category_id: int
    image: Optional[str] = None

class PostCreate(PostBase):
    is_published: bool = True

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=256)
    text: Optional[str] = None
    pub_date: Optional[datetime] = None
    location_id: Optional[int] = None
    category_id: Optional[int] = None
    image: Optional[str] = None
    is_published: Optional[bool] = None

class Post(PostBase):
    id: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True