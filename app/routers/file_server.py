from fastapi import APIRouter, Request, Depends
from uuid import UUID
from app.services.admin_library_service import AdminLibraryService

router = APIRouter()


@router.get("/download/{document_id}")
def download_document(
    request: Request,
    document_id: UUID,
    admin_library_service: AdminLibraryService = Depends(
        AdminLibraryService.get_instance
    ),
):
    return admin_library_service.download_document(document_id=document_id)
