from fastapi import APIRouter, Depends
from uuid import UUID
from app.services.category_service import CategoryService
from app.schemas.category_schema import ICategoryCreate, ICategoryRead, ICategoryUpdate

category_router = APIRouter(prefix="/categories")


@category_router.post("/create", response_model=ICategoryRead)
def create_category(
    category: ICategoryCreate,
    service: CategoryService = Depends(CategoryService.get_instance),
):
    return service.create_category(category)


@category_router.get("/list", response_model=list[ICategoryRead])
def list_categories(service: CategoryService = Depends(CategoryService.get_instance)):
    return service.get_all_categories()


@category_router.get("/{category_id}", response_model=ICategoryRead)
def get_category(
    category_id: UUID, service: CategoryService = Depends(CategoryService.get_instance)
):
    return service.get_category(category_id)


@category_router.put("/update/{category_id}", response_model=ICategoryRead)
def update_category(
    category_id: UUID,
    updated: ICategoryUpdate,
    service: CategoryService = Depends(CategoryService.get_instance),
):
    return service.update_category(category_id, updated)


@category_router.delete("/delete/{category_id}", response_model=ICategoryRead)
def delete_category(
    category_id: UUID, service: CategoryService = Depends(CategoryService.get_instance)
):
    return service.delete_category(category_id)
