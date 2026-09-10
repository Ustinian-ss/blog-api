"""Category repository for database operations."""

from sqlalchemy.orm import Session
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_category(self, category: CategoryCreate) -> Category:
        """Create a new category."""
        new_category = Category(
            name=category.name,
            slug=category.slug,
            description=category.description,
            parent_id=category.parent_id,
            order=category.order,
        )
        self.db.add(new_category)
        self.db.commit()
        self.db.refresh(new_category)
        return new_category

    def get_category_by_id(self, category_id: int) -> Category:
        """Get a category by ID."""
        return self.db.query(Category).filter(Category.id == category_id).first()

    def get_category_by_slug(self, slug: str) -> Category:
        """Get a category by slug."""
        return self.db.query(Category).filter(Category.slug == slug).first()

    def get_categories(self) -> list[Category]:
        """Get all categories."""
        return self.db.query(Category).order_by(Category.order).all()

    def update_category(self, category_id: int, category: CategoryUpdate) -> Category:
        """Update a category."""
        db_category = self.get_category_by_id(category_id)
        if db_category:
            db_category.name = category.name if category.name else db_category.name
            db_category.slug = category.slug if category.slug else db_category.slug
            db_category.description = category.description if category.description else db_category.description
            db_category.parent_id = category.parent_id if category.parent_id else db_category.parent_id
            db_category.order = category.order if category.order else db_category.order
            self.db.commit()
            return db_category
        return None

    def delete_category(self, category_id: int) -> None:
        """Delete a category."""
        db_category = self.get_category_by_id(category_id)
        if db_category:
            self.db.delete(db_category)
            self.db.commit()