from sqlmodel import SQLModel, Field, Relationship
from uuid import UUID
from typing import List

from app.models.base_model import Base


class CategoryBase(SQLModel):
    type: str = Field(
        max_length=25, min_length=3, nullable=False, index=True, unique=True
    )


class Category(Base, CategoryBase, table=True):
    __tablename__ = "categories"

    ebooks: List["Ebook"] = Relationship(
        back_populates="category", sa_relationship_kwargs={"lazy": "select"}
    )
