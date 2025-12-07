from sqlmodel import SQLModel, Field, Relationship, Column as SqlColumn
from sqlalchemy import String, LargeBinary

from typing import Optional

from app.models.base_model import Base


class DocumentBase(SQLModel):
    file_name: str = Field(sa_column=SqlColumn(String, nullable=False))
    content: bytes = Field(sa_column=SqlColumn(LargeBinary, nullable=False))


class Document(Base, DocumentBase, table=True):
    __tablename__ = "documents"

    ebook: Optional["Ebook"] = Relationship(
        back_populates="content",
        sa_relationship_kwargs={"lazy": "select", "uselist": False},
    )
