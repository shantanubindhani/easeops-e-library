# app/repositories/admin_library_repository.py
from uuid import UUID
from typing import Optional, List
from sqlmodel import select, Session
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from app.models.ebook_model import Ebook
from app.models.document_model import Document
from app.models.category_model import Category

from app.repositories.base_repository import BaseRepo
from app.schemas.ebook_schema import IEbookCreate, IEbookUpdate
from loguru import logger


class AdminLibraryRepository(BaseRepo[Ebook]):
    _INSTANCE: "AdminLibraryRepository" = None

    @classmethod
    def get_instance(cls):
        if cls._INSTANCE is None:
            logger.info("Creating an instance of AdminLibraryRepository...")
            cls._INSTANCE = cls(model=Ebook)
        return cls._INSTANCE

    def __init__(self, model: type[Ebook]):
        super().__init__(model)

    def get_by_title(self, *, title: str, db_session: Session | None = None):
        db_session = db_session or self._session
        return db_session.exec(select(Ebook).where(Ebook.title == title)).one_or_none()

    def list_ebooks(
        self,
        *,
        db_session: Session | None = None,
        search: Optional[str] = None,
        category_id: Optional[UUID] = None,
        tags: Optional[List[str]] = None,
    ):
        """
        Return a list of Ebook model instances. Access document and category via relationships.
        """
        db_session = db_session or self._session

        query = select(Ebook)

        if search:
            query = query.where(Ebook.title.ilike(f"%{search}%"))

        if category_id:
            query = query.where(Ebook.category_id == category_id)

        if tags:
            for tag in tags:
                query = query.where(tag == func.any(Ebook.tags))

        return db_session.exec(query).all()

    def create_document(
        self,
        *,
        file_name: str,
        content: bytes,
        db_session: Session | None = None,
    ) -> Document:
        db_session = db_session or self._session
        document = Document(file_name=file_name, content=content)
        db_session.add(document)
        db_session.commit()
        db_session.refresh(document)
        return document

    def get_or_create_category(
        self,
        *,
        category_type: str,
        db_session: Session | None = None,
    ) -> Category:
        db_session = db_session or self._session
        category = db_session.exec(
            select(Category).where(Category.type == category_type)
        ).first()
        if not category:
            category = Category(type=category_type)
            db_session.add(category)
            db_session.commit()
            db_session.refresh(category)
        return category

    def create_ebook(
        self,
        *,
        ebook: IEbookCreate,
        document: Document,
        category: Category,
        db_session: Session | None = None,
    ) -> Ebook:
        db_session = db_session or self._session
        ebook_obj = Ebook(
            title=ebook.title,
            author=ebook.author,
            tags=ebook.tags,
            document_id=document.id,
            category_id=category.id,
        )
        db_session.add(ebook_obj)
        db_session.commit()
        db_session.refresh(ebook_obj)
        logger.info(type(ebook_obj))
        return ebook_obj

    def get_by_id(
        self, ebook_id: UUID, db_session: Session | None = None
    ) -> Optional[Ebook]:
        db_session = db_session or self._session
        return db_session.exec(select(Ebook).where(Ebook.id == ebook_id)).one_or_none()

    def get_document(
        self, document_id: UUID, db_session: Session | None = None
    ) -> Optional[Document]:
        db_session = db_session or self._session
        return db_session.exec(
            select(Document).where(Document.id == document_id)
        ).one_or_none()

    def replace_document_for_ebook(
        self,
        *,
        ebook: Ebook,
        new_file_name: str,
        new_content: bytes,
        db_session: Session | None = None,
    ) -> Document:
        """
        Create a new Document and set ebook.document_id to the new document.
        We keep the old Document row (so history exists) — like a track of updates, if need the old document deletion can be implemented here.
        """
        db_session = db_session or self._session
        new_doc = Document(file_name=new_file_name, content=new_content)
        db_session.add(new_doc)
        db_session.flush()
        # assign new doc to ebook
        ebook.document_id = new_doc.id
        db_session.add(ebook)
        db_session.commit()
        db_session.refresh(new_doc)
        db_session.refresh(ebook)
        return new_doc

    def update_ebook(
        self,
        *,
        ebook: Ebook,
        update_data: dict,
        db_session: Session | None = None,
    ) -> Ebook:
        db_session = db_session or self._session
        try:
            for key, val in update_data.items():
                setattr(ebook, key, val)
            db_session.add(ebook)
            db_session.flush()
            db_session.commit()
            db_session.refresh(ebook)
            return ebook
        except SQLAlchemyError as e:
            db_session.rollback()
            raise

    def delete_ebook(self, ebook_id: UUID, db_session: Session | None = None) -> Ebook:
        db_session = db_session or self._session
        try:
            response = db_session.exec(select(Ebook).where(Ebook.id == ebook_id))
            obj = response.one_or_none()
            db_session.delete(obj)
            db_session.commit()
            return obj
        except SQLAlchemyError:
            db_session.rollback()
            raise
