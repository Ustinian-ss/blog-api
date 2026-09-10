"""Category model."""

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Category(TimestampMixin, Base):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    parent_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("categories.id"), nullable=True)
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Self-referential relationship for nested categories
    # remote_side 必须在父端（many-to-one）：parent 是标量，children 是子分类列表
    parent = relationship("Category", remote_side="Category.id", backref="children")
    posts = relationship("Post", back_populates="category")

    def __repr__(self):
        return f"<Category {self.name}>"