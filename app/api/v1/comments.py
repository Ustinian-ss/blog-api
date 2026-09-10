"""Comment API routes."""

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.comment import CommentCreate, CommentOut
from app.services.comment_service import CommentService
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=CommentOut, status_code=201)
def create_comment(
    comment_in: CommentCreate,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new comment (optional auth)."""
    from app.core.exceptions import UnauthorizedException

    service = CommentService(db)
    # Allow anonymous comments with author_name
    if current_user:
        return service.create_comment(comment_in, user_id=current_user.id)
    if not comment_in.author_name:
        raise UnauthorizedException("Please provide author_name or login")
    return service.create_comment(comment_in)


@router.get("/post/{post_id}", response_model=list[CommentOut])
def list_comments_by_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    """List comments for a post."""
    service = CommentService(db)
    return service.list_comments_by_post(post_id, approved_only=True)


@router.put("/{comment_id}/approve", response_model=CommentOut)
def approve_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Approve a comment (authenticated)."""
    service = CommentService(db)
    return service.approve_comment(comment_id)


@router.delete("/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a comment (authenticated)."""
    service = CommentService(db)
    service.delete_comment(comment_id, current_user.id, is_admin=current_user.role == "admin")