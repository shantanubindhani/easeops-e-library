from typing import Optional
from app.schemas.document_schema import IDocumentRead
from app.schemas.ebook_schema import IEbookResponse


def normalize_tags(tags_field) -> Optional[list]:

    if tags_field is None:
        return None
    if isinstance(tags_field, list):
        return tags_field
    if isinstance(tags_field, str):
        tags_field = tags_field[1:-1]
        return [t.strip() for t in tags_field.split(",") if t.strip()]
    try:
        return list(tags_field)
    except Exception:
        return None


def make_document_read(doc) -> Optional[IDocumentRead]:
    if not doc:
        return None
    return IDocumentRead(id=doc.id, file_name=doc.file_name)


def ebook_to_response(ebook) -> IEbookResponse:
    """
    Convert an Ebook model instance into IEbookResponse schema
    """
    doc = None
    try:
        doc = getattr(ebook, "content", None) or getattr(ebook, "document", None)
    except Exception:
        doc = None

    doc_read = make_document_read(doc)

    tags = normalize_tags(getattr(ebook, "tags", None))

    category_name = None
    try:
        category_obj = getattr(ebook, "category", None)
        category_name = category_obj.type if category_obj else None
    except Exception:
        category_name = None

    return IEbookResponse(
        id=ebook.id,
        title=ebook.title,
        author=ebook.author,
        tags=tags,
        category=category_name,
        document=doc_read,
    )
