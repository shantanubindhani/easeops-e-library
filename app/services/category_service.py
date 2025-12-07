from uuid import UUID
from fastapi import HTTPException, status
from app.models.category_model import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category_schema import ICategoryCreate, ICategoryRead, ICategoryUpdate


class CategoryService:
    _INSTANCE: "CategoryService" = None
    _category_repo: CategoryRepository = None

    def __init__(self, repo: CategoryRepository):
        self._category_repo = repo

    @classmethod
    def get_instance(cls):
        if cls._INSTANCE is None:
            cls._INSTANCE = cls(CategoryRepository.get_instance())
        return cls._INSTANCE

    def create_category(self, category: ICategoryCreate) -> ICategoryRead:
        existing = self._category_repo.get_by_type(category.type)
        if existing:
            return ICategoryRead(id=existing.id, type=existing.type)
        new_cat = self._category_repo.create(obj_in=Category(type=category.type))
        return ICategoryRead(id=new_cat.id, type=new_cat.type)

    def get_all_categories(self) -> list[ICategoryRead]:
        cats = self._category_repo.get_all()
        return [ICategoryRead(id=c.id, type=c.type) for c in cats]

    def get_category(self, category_id: UUID) -> ICategoryRead:
        cat = self._category_repo.get(_id=category_id)
        if not cat:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Category not found")
        return ICategoryRead(id=cat.id, type=cat.type)

    def update_category(
        self, category_id: UUID, updated: ICategoryUpdate
    ) -> ICategoryRead:
        cat = self._category_repo.get(_id=category_id)
        if not cat:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Category not found")
        updated_cat = self._category_repo.update(obj_current=cat, obj_new=updated)
        return ICategoryRead(id=updated_cat.id, type=updated_cat.type)

    def delete_category(self, category_id: UUID) -> ICategoryRead:
        deleted_cat = self._category_repo.delete_if_no_ebooks(category_id)
        return ICategoryRead(id=deleted_cat.id, type=deleted_cat.type)
