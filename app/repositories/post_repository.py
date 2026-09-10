"""Post repository for database operations."""

from typing import Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.post import Post
from app.models.tag import Tag
from app.models.category import Category


class PostRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_post(self, post_data: dict) -> Post:
        """Create a new post from dict."""
        # Extract tag_ids before creating the post
        tag_ids = post_data.pop("tag_ids", [])
        post = Post(**post_data)
        self.db.add(post)
        self.db.flush()  # Get post.id before commit

        # Associate tags
        if tag_ids:
            tags = self.db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
            post.tags = tags

        self.db.commit()
        self.db.refresh(post)
        return post

    def get_post_by_id(self, post_id: int) -> Post:
        """Get a post by ID (with author/category/tags eager-loaded)."""
        return (
            self.db.query(Post)
            .options(
                joinedload(Post.author),
                joinedload(Post.category),
                selectinload(Post.tags),
            )
            .filter(Post.id == post_id)
            .first()
        )

    def get_post_by_slug(self, slug: str) -> Optional[Post]:
        """Get a post by slug."""
        return self.db.query(Post).filter(Post.slug == slug).first()

    def get_posts_paginated(
        self,
        page: int = 1,
        page_size: int = 10,
        category_id: Optional[int] = None,
        tag_id: Optional[int] = None,
        status: Optional[str] = None,
        author_id: Optional[int] = None,
    ) -> tuple[list[Post], int]:
        """Get paginated posts with optional filters.

        eager loading 避免 PostOut 序列化 author/category/tags 时的 N+1 查询。
        """
        query = self.db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.category),
            selectinload(Post.tags),
        )

        if category_id:
            query = query.filter(Post.category_id == category_id)
        if tag_id:
            query = query.join(Post.tags).filter(Tag.id == tag_id)
        if status:
            query = query.filter(Post.status == status)
        if author_id is not None:
            query = query.filter(Post.user_id == author_id)

        total = query.count()
        posts = (
            query.order_by(desc(Post.is_top), desc(Post.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return posts, total

    def update_post(self, post_id: int, update_data: dict) -> Post:
        """Update a post from dict."""
        db_post = self.get_post_by_id(post_id)
        if not db_post:
            return None

        # Handle tag_ids specially
        tag_ids = update_data.pop("tag_ids", None)
        if tag_ids is not None:
            tags = self.db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
            db_post.tags = tags

        for key, value in update_data.items():
            setattr(db_post, key, value)

        self.db.commit()
        self.db.refresh(db_post)
        return db_post

    def delete_post(self, post_id: int) -> None:
        """Delete a post."""
        db_post = self.get_post_by_id(post_id)
        if db_post:
            self.db.delete(db_post)
            self.db.commit()
