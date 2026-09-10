"""Post service for business logic."""

import secrets
from typing import Optional

from sqlalchemy.orm import Session

from app.models.post import Post
from app.models.user import User
from app.repositories.post_repository import PostRepository
from app.schemas.post import PostCreate, PostUpdate
from app.core.exceptions import NotFoundException, ForbiddenException
from app.utils.slugify import slugify
from app.utils.markdown_utils import render_markdown


class PostService:
    def __init__(self, db: Session):
        self.repo = PostRepository(db)

    def _unique_slug(self, title: str) -> str:
        """生成唯一 slug：中文等非 ASCII 标题 slug 为空时回退为 post-随机后缀；
        与现有 slug 冲突时追加短随机后缀，避免 unique 约束炸出裸 500。"""
        base = slugify(title) or "post"
        slug = base
        while self.repo.get_post_by_slug(slug):
            slug = f"{base}-{secrets.token_hex(3)}"
        return slug

    def create_post(self, post_in: PostCreate, user_id: int) -> Post:
        """Create a new post."""
        post_data = post_in.model_dump()
        post_data["slug"] = self._unique_slug(post_data["title"])
        post_data["user_id"] = user_id
        post_data["content_html"] = render_markdown(post_data["content"])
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
            new_slug = slugify(update_data["title"])
            # 标题未变（slug 相同）或新 slug 未被占用时才更新
            if new_slug and new_slug != post.slug and self.repo.get_post_by_slug(new_slug):
                update_data["slug"] = self._unique_slug(update_data["title"])
            elif new_slug and new_slug != post.slug:
                update_data["slug"] = new_slug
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
        viewer: Optional[User] = None,
    ) -> tuple[list[Post], int]:
        """List posts with pagination, filters and draft protection.

        - 匿名访问：只返回已发布文章（status 参数被忽略）。
        - 已认证访问：status=draft 只返回 viewer 自己的草稿；
          未指定 status 时返回全部已发布文章。
        """
        if viewer is None:
            status = "published"
        elif status == "draft":
            # 只看自己的草稿
            posts, total = self.repo.get_posts_paginated(
                page=page, page_size=page_size,
                category_id=category_id, tag_id=tag_id,
                status="draft", author_id=viewer.id,
            )
            return posts, total
        elif status is None:
            status = "published"

        return self.repo.get_posts_paginated(
            page=page, page_size=page_size,
            category_id=category_id, tag_id=tag_id,
            status=status,
        )
