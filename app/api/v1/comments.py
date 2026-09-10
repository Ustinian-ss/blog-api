"""Comment API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.comment import CommentCreate, CommentOut
from app.services.comment_service import CommentService
from app.core.security import get_current_user, get_current_user_optional
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=CommentOut, status_code=201)
def create_comment(
    comment_in: CommentCreate,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Create a new comment (optional auth: anonymous with author_name)."""
    from app.core.exceptions import UnauthorizedException

    service = CommentService(db)
    if current_user:
        return service.create_comment(comment_in, user_id=current_user.id)
    if not comment_in.author_name:
        raise UnauthorizedException("Please provide author_name or login")
    return service.create_comment(comment_in)


@router.get("/post/{post_id}", response_model=list[CommentOut])
def list_comments_by_post(
    post_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List approved comments for a post (paginated)."""
    service = CommentService(db)
    comments = service.list_comments_by_post(post_id, approved_only=True)
    start = (page - 1) * page_size
    return comments[start:start + page_size]


@router.put("/{comment_id}/approve", response_model=CommentOut)
def approve_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Approve a comment (admin or the post's author only)."""
    service = CommentService(db)
    comment = service.get_by_id(comment_id)
    is_admin = current_user.role == "admin"
    is_post_author = comment.post.user_id == current_user.id
    if not (is_admin or is_post_author):
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException("Only the post author or an admin can approve comments")
    return service.approve_comment(comment_id)


@router.delete("/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a comment (author of the comment, admin, or author of the post)."""
    service = CommentService(db)
    comment = service.get_by_id(comment_id)
    is_admin = current_user.role == "admin"
    is_comment_author = comment.user_id == current_user.id
    is_post_author = comment.post.user_id == current_user.id
    if not (is_admin or is_comment_author or is_post_author):
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException("You can only delete your own comments")
    # 路由层已完成授权（管理员/评论作者/文章作者任一即可）
    service.delete_comment(comment_id, current_user.id, is_admin=True)
