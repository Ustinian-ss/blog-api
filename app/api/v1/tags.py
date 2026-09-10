"""Tag API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.tag import TagCreate, TagOut
from app.services.tag_service import TagService
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=TagOut, status_code=201)
def create_tag(
    tag_in: TagCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new tag (authenticated)."""
    service = TagService(db)
    return service.create_tag(tag_in)


@router.get("/", response_model=list[TagOut])
def list_tags(db: Session = Depends(get_db)):
    """List all tags."""
    service = TagService(db)
    return service.list_tags()


@router.get("/{tag_id}", response_model=TagOut)
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    """Get tag by ID."""
    service = TagService(db)
    return service.get_by_id(tag_id)


@router.put("/{tag_id}", response_model=TagOut)
def update_tag(
    tag_id: int,
    tag_in: TagCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a tag (authenticated)."""
    service = TagService(db)
    return service.update_tag(tag_id, tag_in)


@router.delete("/{tag_id}", status_code=204)
def delete_tag(
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a tag (authenticated)."""
    service = TagService(db)
    service.delete_tag(tag_id)