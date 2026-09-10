"""Tag service for business logic."""

from sqlalchemy.orm import Session

from app.models.tag import Tag
from app.repositories.tag_repository import TagRepository
from app.schemas.tag import TagCreate
from app.core.exceptions import ConflictException, NotFoundException


class TagService:
    def __init__(self, db: Session):
        self.repo = TagRepository(db)

    def create_tag(self, tag_in: TagCreate) -> Tag:
        """Create a new tag."""
        existing = self.repo.get_tag_by_slug(tag_in.slug)
        if existing:
            raise ConflictException("Tag slug already exists")
        return self.repo.create_tag(tag_in)

    def get_by_id(self, tag_id: int) -> Tag:
        """Get tag by ID."""
        tag = self.repo.get_tag_by_id(tag_id)
        if not tag:
            raise NotFoundException("Tag not found")
        return tag

    def update_tag(self, tag_id: int, tag_in: TagCreate) -> Tag:
        """Update a tag."""
        tag = self.repo.update_tag(tag_id, tag_in)
        if not tag:
            raise NotFoundException("Tag not found")
        return tag

    def delete_tag(self, tag_id: int) -> None:
        """Delete a tag."""
        self.get_by_id(tag_id)
        self.repo.delete_tag(tag_id)

    def list_tags(self) -> list[Tag]:
        """Get all tags."""
        return self.repo.get_tags()