"""Comment repository for database operations."""

from sqlalchemy.orm import Session
from app.models.comment import Comment


class CommentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_comment(self, comment_data: dict) -> Comment:
        """Create a new comment from dict."""
        comment = Comment(**comment_data)
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def get_comment_by_id(self, comment_id: int) -> Comment:
        """Get a comment by ID."""
        return self.db.query(Comment).filter(Comment.id == comment_id).first()

    def get_comments_by_post(self, post_id: int, approved_only: bool = True) -> list[Comment]:
        """Get comments by post ID."""
        query = self.db.query(Comment).filter(Comment.post_id == post_id)
        if approved_only:
            query = query.filter(Comment.is_approved == True)
        return query.order_by(Comment.created_at.asc()).all()

    def approve_comment(self, comment_id: int) -> Comment:
        """Approve a comment."""
        comment = self.get_comment_by_id(comment_id)
        if comment:
            comment.is_approved = True
            self.db.commit()
            self.db.refresh(comment)
        return comment

    def update_comment(self, comment_id: int, update_data: dict) -> Comment:
        """Update a comment from dict."""
        db_comment = self.get_comment_by_id(comment_id)
        if db_comment:
            for key, value in update_data.items():
                setattr(db_comment, key, value)
            self.db.commit()
            self.db.refresh(db_comment)
        return db_comment

    def delete_comment(self, comment_id: int) -> None:
        """Delete a comment."""
        db_comment = self.get_comment_by_id(comment_id)
        if db_comment:
            self.db.delete(db_comment)
            self.db.commit()