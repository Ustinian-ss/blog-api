"""Post service for business logic."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.post import Post
from app.repositories.post_repository import PostRepository
from app.schemas.post import PostCreate, PostUpdate
from app.core.exceptions import NotFoundException, ForbiddenException
from app.utils.slugify import slugify
from app.utils.markdown_utils import render_markdown


class PostService:
    def __init__(self, db: Session):
        self.repo = PostRepository(db)

    def create_post(self, post_in: PostCreate, user_id: int) -> Post:
        """Create a new post."""
        post_data = post_in.model_dump()
        post_data["slug"] = slugify(post_in.title)
        post_data["user_id"] = user_id
        post_data["content_html"] = render_markdown(post_in.content)
        return self.repo.create_post(post_data)

    def get_by_id(self, post_id: int) -> Post:
        """Get post by ID."""
        post = self.repo.get_post_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")
        return post

    def update_post(self, post_id: int, post_in: PostUpdate, user_id: int) -> Post:
        """Update a post."""
        post = self.get_by_id(post_id)
        if post.user_id != user_id:
            raise ForbiddenException("You can only edit your own posts")

        update_data = post_in.model_dump(exclude_unset=True)
        if "title" in update_data:
            update_data["slug"] = slugify(update_data["title"])
        if "content" in update_data:
            update_data["content_html"] = render_markdown(update_data["content"])

        return self.repo.update_post(post_id, update_data)

    def delete_post(self, post_id: int, user_id: int) -> None:
        """Delete a post."""
        post = self.get_by_id(post_id)
        if post.user_id != user_id:
            raise ForbiddenException("You can only delete your own posts")
        self.repo.delete_post(post_id)

    def list_posts(
        self,
        page: int = 1,
        page_size: int = 10,
        category_id: Optional[int] = None,
        tag_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> tuple[list[Post], int]:
        """List posts with pagination and filters."""
        return self.repo.get_posts_paginated(
            page=page,
            page_size=page_size,
            category_id=category_id,
            tag_id=tag_id,
            status=status,
        )