"""Comment service for business logic."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.repositories.comment_repository import CommentRepository
from app.schemas.comment import CommentCreate
from app.core.exceptions import NotFoundException, ForbiddenException


class CommentService:
    def __init__(self, db: Session):
        self.repo = CommentRepository(db)

    def create_comment(self, comment_in: CommentCreate, user_id: Optional[int] = None) -> Comment:
        """Create a new comment."""
        comment_data = comment_in.model_dump()
        if user_id:
            comment_data["user_id"] = user_id
        return self.repo.create_comment(comment_data)

    def get_by_id(self, comment_id: int) -> Comment:
        """Get comment by ID."""
        comment = self.repo.get_comment_by_id(comment_id)
        if not comment:
            raise NotFoundException("Comment not found")
        return comment

    def approve_comment(self, comment_id: int) -> Comment:
        """Approve a comment."""
        comment = self.get_by_id(comment_id)
        return self.repo.approve_comment(comment_id)

    def delete_comment(self, comment_id: int, user_id: int, is_admin: bool = False) -> None:
        """Delete a comment.

        权限校验（管理员/评论作者/文章作者）由路由层完成；
        本方法仅保留兜底校验：管理员或评论作者。
        """
        comment = self.get_by_id(comment_id)
        if not is_admin and comment.user_id != user_id:
            raise ForbiddenException("You can only delete your own comments")
        self.repo.delete_comment(comment_id)

    def list_comments_by_post(self, post_id: int, approved_only: bool = True) -> list[Comment]:
        """Get comments for a post."""
        return self.repo.get_comments_by_post(post_id, approved_only)