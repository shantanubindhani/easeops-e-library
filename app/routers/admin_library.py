# app/routers/admin_library_router.py
from fastapi import APIRouter, Depends, Request, Form, File, UploadFile, Path
from uuid import UUID
from typing import Optional
from app.services.admin_library_service import AdminLibraryService
from app.schemas.ebook_schema import (
    IEbookCreate,
    IEbookListRow,
    IEbookResponse,
)

router = APIRouter(prefix="/library")


@router.get("/all")
def get_all_ebooks(
    request: Request,
    admin_library_service: AdminLibraryService = Depends(
        AdminLibraryService.get_instance
    ),
) -> IEbookListRow:
    data = admin_library_service.get_all_ebooks()
    return data


@router.post("/create")
def create_admin_ebook_entry(
    request: Request,
    title: str = Form(...),
    author: str = Form(...),
    tags: str = Form(...),
    category: str = Form(...),
    file: UploadFile = File(...),
    admin_library_service: AdminLibraryService = Depends(
        AdminLibraryService.get_instance
    ),
) -> IEbookResponse:
    tags_list = [t.strip() for t in tags.split(",") if t.strip()]

    ebook = IEbookCreate(title=title, author=author, tags=tags_list, category=category)

    data = admin_library_service.create_ebook(
        ebook=ebook,
        file=file,
    )
    return data


@router.post("/update/{ebook_id}")
def update_ebook_entry(
    request: Request,
    ebook_id: UUID = Path(...),
    title: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    admin_library_service: AdminLibraryService = Depends(
        AdminLibraryService.get_instance
    ),
) -> IEbookResponse:
    """
    Update behaves similarly to create: accepts form fields and optional file for replacement.
    Only provided fields will be updated.
    """
    updated_data = {}
    if title is not None:
        updated_data["title"] = title
    if author is not None:
        updated_data["author"] = author
    if tags is not None:
        updated_data["tags"] = [t.strip() for t in tags.split(",") if t.strip()]
    if category is not None:
        # pass raw 'category' string — service will handle get_or_create
        updated_data["category"] = category

    data = admin_library_service.update_ebook(
        ebook_id=ebook_id,
        updated_data=updated_data,
        file=file,
    )
    return data


@router.delete("/delete/{ebook_id}")
def delete_ebook_entry(
    request: Request,
    ebook_id: UUID,
    admin_library_service: AdminLibraryService = Depends(
        AdminLibraryService.get_instance
    ),
) -> IEbookResponse:
    data = admin_library_service.delete(ebook_id=ebook_id)
    return data
