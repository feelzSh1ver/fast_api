from pydantic import BaseModel, Field, validator
from typing import Optional

class CategoryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=256)
    description: Optional[str] = ""

    @validator('title')
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Название категории не может быть пустым')
        return v

class CategoryCreate(CategoryBase):
    slug: str = Field(
        ...,
        pattern=r'^[a-zA-Z0-9_-]+$',
        description="Идентификатор страницы для URL; разрешены символы латиницы, цифры, дефис и подчёркивание."
    )

class CategoryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=256)
    description: Optional[str] = None
    slug: Optional[str] = Field(
        None,
        pattern=r'^[a-zA-Z0-9_-]+$'
    )

    @validator('title')
    def title_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Название категории не может быть пустым')
        return v

class Category(CategoryBase):
    id: int
    slug: str

    class Config:
        from_attributes = True