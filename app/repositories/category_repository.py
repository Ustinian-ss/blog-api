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
        """Update a category（exclude_unset 语义，order=0/空描述均可生效）。"""
        db_category = self.get_category_by_id(category_id)
        if not db_category:
            return None
        updates = category.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(db_category, field, value)
        self.db.commit()
        return db_category

    def delete_category(self, category_id: int) -> None:
        """Delete a category."""
        db_category = self.get_category_by_id(category_id)
        if db_category:
            self.db.delete(db_category)
            self.db.commit()