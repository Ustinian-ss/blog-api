"""Category service for business logic."""

from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.core.exceptions import ConflictException, NotFoundException


class CategoryService:
    def __init__(self, db: Session):
        self.repo = CategoryRepository(db)

    def create_category(self, category_in: CategoryCreate) -> Category:
        """Create a new category."""
        existing = self.repo.get_category_by_slug(category_in.slug)
        if existing:
            raise ConflictException("Category slug already exists")
        return self.repo.create_category(category_in)

    def get_by_id(self, category_id: int) -> Category:
        """Get category by ID."""
        category = self.repo.get_category_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        return category

    def update_category(self, category_id: int, category_in: CategoryUpdate) -> Category:
        """Update a category."""
        category = self.repo.update_category(category_id, category_in)
        if not category:
            raise NotFoundException("Category not found")
        return category

    def delete_category(self, category_id: int) -> None:
        """Delete a category."""
        self.get_by_id(category_id)  # Raises NotFoundException if missing
        self.repo.delete_category(category_id)

    def list_categories(self) -> list[Category]:
        """Get all categories."""
        return self.repo.get_categories()