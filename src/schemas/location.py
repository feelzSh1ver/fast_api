from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class LocationBase(BaseModel):
    name: str = Field(max_length=256)

class LocationCreate(LocationBase):
    is_published: bool = True

class LocationUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=256)
    is_published: Optional[bool] = None

class Location(LocationBase):
    id: int
    is_published: bool
    created_at: datetime

    class Config:
        from_attributes = True