# app/schemas/ebook_schema.py
from uuid import UUID
from typing import Optional, List
from pydantic import BaseModel

from app.models.ebook_model import EbookBase
from app.schemas.category_schema import ICategoryRead
from app.schemas.document_schema import IDocumentRead


class IEbookCreate(BaseModel):
    title: str
    author: str
    tags: List[str]
    category: str


class IEbookRead(BaseModel):
    id: UUID
    title: str
    author: str
    tags: Optional[List[str]]
    category: Optional[str]


class IEbookResponse(IEbookRead):
    document: IDocumentRead


class IEbookUpdate(EbookBase):
    title: Optional[str] = None
    author: Optional[str] = None
    tags: Optional[List[str]] = None
    category_id: Optional[UUID] = None
    content_id: Optional[UUID] = None


class IEbookListRead(BaseModel):
    id: UUID
    title: str
    author: str
    tags: Optional[List[str]]
    category: ICategoryRead


class IEbookListRow(BaseModel):
    items: List[IEbookResponse]
