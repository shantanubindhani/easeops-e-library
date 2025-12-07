from uuid import UUID
from pydantic import BaseModel

from app.models.document_model import DocumentBase


class IDocumentCreate(DocumentBase):
    id: UUID


class IDocumentRead(BaseModel):
    id: UUID
    file_name: str


class IDocumentDetailedRead(BaseModel):
    id: UUID
    file_name: str
    content: bytes
