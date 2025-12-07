from uuid import UUID
from pydantic import BaseModel
from typing import List

from app.models.category_model import CategoryBase


class ICategoryCreate(CategoryBase):
    pass


class ICategoryRead(BaseModel):
    id: UUID
    type: str


class ICategoryUpdate(BaseModel):
    type: str
