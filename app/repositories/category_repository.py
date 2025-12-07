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
from fastapi import HTTPException, status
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

    def get_by_title(
        self, *, title: str, db_session: Session | None = None
    ) -> Optional[Ebook]:
        db_session = db_session or self._session
        try:
            return db_session.exec(
                select(Ebook).where(Ebook.title == title)
            ).one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching ebook by title {title}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def list_ebooks(
        self,
        *,
        db_session: Session | None = None,
        search: Optional[str] = None,
        category_id: Optional[UUID] = None,
        tags: Optional[List[str]] = None,
    ) -> List[Ebook]:
        db_session = db_session or self._session
        try:
            query = select(Ebook)
            if search:
                query = query.where(Ebook.title.ilike(f"%{search}%"))
            if category_id:
                query = query.where(Ebook.category_id == category_id)
            if tags:
                for tag in tags:
                    query = query.where(tag == func.any(Ebook.tags))
            return db_session.exec(query).all()
        except SQLAlchemyError as e:
            logger.error(f"Error listing ebooks: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def create_document(
        self, *, file_name: str, content: bytes, db_session: Session | None = None
    ) -> Document:
        db_session = db_session or self._session
        try:
            document = Document(file_name=file_name, content=content)
            db_session.add(document)
            db_session.commit()
            db_session.refresh(document)
            return document
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error creating document {file_name}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def get_or_create_category(
        self, *, category_type: str, db_session: Session | None = None
    ) -> Category:
        db_session = db_session or self._session
        try:
            category = db_session.exec(
                select(Category).where(Category.type == category_type)
            ).first()
            if not category:
                category = Category(type=category_type)
                db_session.add(category)
                db_session.commit()
                db_session.refresh(category)
            return category
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error getting or creating category {category_type}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def create_ebook(
        self,
        *,
        ebook: IEbookCreate,
        document: Document,
        category: Category,
        db_session: Session | None = None,
    ) -> Ebook:
        db_session = db_session or self._session
        try:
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
            return ebook_obj
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error creating ebook {ebook.title}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def get_by_id(
        self, ebook_id: UUID, db_session: Session | None = None
    ) -> Optional[Ebook]:
        db_session = db_session or self._session
        try:
            return db_session.exec(
                select(Ebook).where(Ebook.id == ebook_id)
            ).one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def get_document(
        self, document_id: UUID, db_session: Session | None = None
    ) -> Optional[Document]:
        db_session = db_session or self._session
        try:
            return db_session.exec(
                select(Document).where(Document.id == document_id)
            ).one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching document {document_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def replace_document_for_ebook(
        self,
        *,
        ebook: Ebook,
        new_file_name: str,
        new_content: bytes,
        db_session: Session | None = None,
    ) -> Document:
        db_session = db_session or self._session
        try:
            new_doc = Document(file_name=new_file_name, content=new_content)
            db_session.add(new_doc)
            db_session.flush()
            ebook.document_id = new_doc.id
            db_session.add(ebook)
            db_session.commit()
            db_session.refresh(new_doc)
            db_session.refresh(ebook)
            return new_doc
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error replacing document for ebook {ebook.id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def update_ebook(
        self, *, ebook: Ebook, update_data: dict, db_session: Session | None = None
    ) -> Ebook:
        db_session = db_session or self._session
        try:
            for key, val in update_data.items():
                setattr(ebook, key, val)
            db_session.add(ebook)
            db_session.commit()
            db_session.refresh(ebook)
            return ebook
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error updating ebook {ebook.id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

    def delete_ebook(self, ebook_id: UUID, db_session: Session | None = None) -> Ebook:
        db_session = db_session or self._session
        try:
            ebook = db_session.exec(
                select(Ebook).where(Ebook.id == ebook_id)
            ).one_or_none()
            if not ebook:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Ebook not found"
                )
            db_session.delete(ebook)
            db_session.commit()
            return ebook
        except SQLAlchemyError as e:
            db_session.rollback()
            logger.error(f"Error deleting ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )
