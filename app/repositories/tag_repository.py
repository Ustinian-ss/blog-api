"""Tag repository for database operations."""

from sqlalchemy.orm import Session
from app.models.tag import Tag
from app.schemas.tag import TagCreate


class TagRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_tag(self, tag: TagCreate) -> Tag:
        """Create a new tag."""
        new_tag = Tag(name=tag.name, slug=tag.slug)
        self.db.add(new_tag)
        self.db.commit()
        self.db.refresh(new_tag)
        return new_tag

    def get_tag_by_id(self, tag_id: int) -> Tag:
        """Get a tag by ID."""
        return self.db.query(Tag).filter(Tag.id == tag_id).first()

    def get_tag_by_slug(self, slug: str) -> Tag:
        """Get a tag by slug."""
        return self.db.query(Tag).filter(Tag.slug == slug).first()

    def get_tags(self) -> list[Tag]:
        """Get all tags."""
        return self.db.query(Tag).all()

    def update_tag(self, tag_id: int, tag: TagCreate) -> Tag:
        """Update a tag."""
        db_tag = self.get_tag_by_id(tag_id)
        if db_tag:
            db_tag.name = tag.name
            db_tag.slug = tag.slug
            self.db.commit()
            return db_tag
        return None

    def delete_tag(self, tag_id: int) -> None:
        """Delete a tag."""
        db_tag = self.get_tag_by_id(tag_id)
        if db_tag:
            self.db.delete(db_tag)
            self.db.commit()