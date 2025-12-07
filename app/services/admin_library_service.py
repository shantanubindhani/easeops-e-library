from uuid import UUID
from fastapi import HTTPException, status, UploadFile
from app.repositories.admin_library_repository import AdminLibraryRepository
from app.schemas.ebook_schema import (
    IEbookCreate,
    IEbookListRow,
    IEbookResponse,
)
from loguru import logger
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional
from app.utils.common_utils import ebook_to_response
from starlette.responses import StreamingResponse
import io


class AdminLibraryService:
    _INSTANCE: "AdminLibraryService" = None
    _admin_library_repository: AdminLibraryRepository = None

    def __init__(self, repo: AdminLibraryRepository):
        self._admin_library_repository = repo

    @classmethod
    def get_instance(cls):
        if cls._INSTANCE is None:
            logger.info("Creating an instance of AdminLibraryService...")
            repo = AdminLibraryRepository.get_instance()
            cls._INSTANCE = AdminLibraryService(repo)
        return cls._INSTANCE

    def get_all_ebooks(self) -> IEbookListRow:
        """
        Returns IEbookListRow-like collection (IEbookListRead) containing IEbookResponse items.
        """
        try:
            ebooks = self._admin_library_repository.list_ebooks()
            if not ebooks:
                logger.info("No ebooks found in the database.")
                return IEbookListRow(items=[])

            items = []
            for e in ebooks:
                try:
                    items.append(ebook_to_response(e))
                except Exception as ve:
                    logger.warning(f"Skipping ebook due to conversion error: {ve}")

            return IEbookListRow(items=items)

        except SQLAlchemyError as e:
            logger.error(f"Database error while fetching ebooks: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error fetching ebooks from database",
            )

    def create_ebook(self, ebook: IEbookCreate, file: UploadFile) -> IEbookResponse:
        """Create a new ebook and return IEbookResponse"""
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files allowed"
            )
        try:
            file_name = file.filename
            content = file.file.read()
            document = self._admin_library_repository.create_document(
                file_name=file_name,
                content=content,
            )
            category = self._admin_library_repository.get_or_create_category(
                category_type=ebook.category,
            )
            result = self._admin_library_repository.create_ebook(
                ebook=ebook,
                document=document,
                category=category,
            )
            return ebook_to_response(result)

        except SQLAlchemyError as e:
            logger.error(f"Database error while creating ebook: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error while creating ebook",
            )
        except Exception as e:
            logger.error(f"Unexpected error while creating ebook: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error while creating ebook",
            )

    def update_ebook(
        self,
        ebook_id: UUID,
        updated_data: dict,
        file: Optional[UploadFile] = None,
    ) -> IEbookResponse:
        """
        Update ebook fields. `updated_data` is a dict with keys to update (title, author, tags, category).
        If file is provided, it will be replaced.
        """
        try:
            existing = self._admin_library_repository.get_by_id(ebook_id)
            if not existing:
                logger.warning(f"Ebook with ID {ebook_id} not found for update.")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Ebook not found"
                )

            if "category" in updated_data and updated_data["category"]:
                category = self._admin_library_repository.get_or_create_category(
                    category_type=updated_data["category"]
                )
                updated_data["category_id"] = category.id
                updated_data.pop("category", None)

            if "tags" in updated_data and isinstance(updated_data["tags"], str):
                updated_data["tags"] = [
                    t.strip() for t in updated_data["tags"].split(",") if t.strip()
                ]

            if file:
                if file.content_type != "application/pdf":
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Only PDF files allowed",
                    )
                new_content = file.file.read()
                new_doc = self._admin_library_repository.replace_document_for_ebook(
                    ebook=existing,
                    new_file_name=file.filename,
                    new_content=new_content,
                )

            updated = self._admin_library_repository.update_ebook(
                ebook=existing, update_data=updated_data
            )

            return ebook_to_response(updated)

        except SQLAlchemyError as e:
            logger.error(f"Database error while updating ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error updating ebook in database",
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error while updating ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unexpected error while updating ebook",
            )

    def delete(self, ebook_id: UUID) -> IEbookResponse:
        """Delete an existing ebook and return IEbookResponse for the deleted row"""
        try:
            existing = self._admin_library_repository.get_by_id(ebook_id)
            logger.info(f"FOUND : {existing}")
            if not existing:
                logger.warning(f"Ebook with ID {ebook_id} not found for deletion.")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Ebook not found"
                )

            deleted = self._admin_library_repository.delete_ebook(ebook_id)
            return ebook_to_response(deleted)

        except SQLAlchemyError as e:
            logger.error(f"Database error while deleting ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error deleting ebook from database",
            )
        except Exception as e:
            logger.error(f"Unexpected error while deleting ebook {ebook_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unexpected error while deleting ebook",
            )

    def download_document(self, document_id: UUID):
        try:
            doc = self._admin_library_repository.get_document(document_id)
            if not doc:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
                )
            # create StreamingResponse from bytes
            stream = io.BytesIO(doc.content)
            headers = {"Content-Disposition": f'attachment; filename="{doc.file_name}"'}
            return StreamingResponse(
                stream, media_type="application/pdf", headers=headers
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error while fetching document {document_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error fetching document",
            )
