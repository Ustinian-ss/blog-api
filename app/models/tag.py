"""Tag model and PostTag association table."""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


# Association table for many-to-many relationship
post_tags = Table(
    "post_tags",
    Base.metadata,
    Column("post_id", Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, default=datetime.utcnow, nullable=False),
)


class Tag(TimestampMixin, Base):
    __tablename__ = "tags"

    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)

    # Many-to-many with Post
    posts = relationship("Post", secondary=post_tags, back_populates="tags")

    @property
    def post_count(self) -> int:
        """已发布文章数（供序列化使用）。"""
        return len([p for p in self.posts if p.status == "published"])

    def __repr__(self):
        return f"<Tag {self.name}>"


# Keep PostTag for backward compatibility
PostTag = post_tags