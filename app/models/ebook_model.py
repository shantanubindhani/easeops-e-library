from uuid import UUID
from typing import List, Optional

from sqlmodel import SQLModel, Field, Relationship, Column as SqlColumn
from sqlalchemy import String

from app.models.base_model import Base


class EbookBase(SQLModel):
    title: str = Field(sa_column=SqlColumn(String, nullable=False, unique=True))
    author: str = Field(sa_column=SqlColumn(String, nullable=False))
    tags: Optional[List[str]] = Field(default=None, sa_column=SqlColumn(String))

    document_id: UUID = Field(
        foreign_key="documents.id", nullable=False, ondelete="CASCADE"
    )

    category_id: UUID = Field(foreign_key="categories.id", nullable=False)


class Ebook(Base, EbookBase, table=True):
    __tablename__ = "ebooks"

    content: "Document" = Relationship(
        back_populates="ebook", sa_relationship_kwargs={"lazy": "select"}
    )

    category: "Category" = Relationship(
        back_populates="ebooks", sa_relationship_kwargs={"lazy": "select"}
    )
