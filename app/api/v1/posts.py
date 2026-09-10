"""Post API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.post import PostCreate, PostUpdate, PostOut, PostList
from app.services.post_service import PostService
from app.core.security import get_current_user
from app.core.pagination import PaginationParams
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=PostOut, status_code=201)
def create_post(
    post_in: PostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new post (authenticated)."""
    service = PostService(db)
    return service.create_post(post_in, current_user.id)


@router.get("/", response_model=PostList)
def list_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    category_id: Optional[int] = Query(None),
    tag_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """List posts with pagination and filters."""
    import math
    service = PostService(db)
    posts, total = service.list_posts(
        page=page, page_size=page_size,
        category_id=category_id, tag_id=tag_id, status=status,
    )
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(total / page_size) if total > 0 else 0,
    }


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    """Get post by ID."""
    service = PostService(db)
    return service.get_by_id(post_id)


@router.put("/{post_id}", response_model=PostOut)
def update_post(
    post_id: int,
    post_in: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a post."""
    service = PostService(db)
    return service.update_post(post_id, post_in, current_user.id)


@router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a post."""
    service = PostService(db)
    service.delete_post(post_id, current_user.id)