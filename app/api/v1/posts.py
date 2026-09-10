"""Post API routes."""

import math
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.post import PostCreate, PostUpdate, PostOut, PostList
from app.services.post_service import PostService
from app.core.security import get_current_user, get_current_user_optional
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
    status: Optional[str] = Query(None, pattern="^(draft|published)$"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """List posts with pagination and filters.

    草稿保护：匿名用户只能看到已发布文章；
    已认证用户请求 status=draft 时只返回自己的草稿，其余仍为已发布。
    """
    service = PostService(db)
    posts, total = service.list_posts(
        page=page,
        page_size=page_size,
        category_id=category_id,
        tag_id=tag_id,
        status=status,
        viewer=current_user,
    )
    return {
        "items": posts,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(total / page_size) if total > 0 else 0,
    }


@router.get("/{post_id}", response_model=PostOut)
def get_post(
    post_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Get post by ID（草稿仅作者本人或管理员可见）。"""
    service = PostService(db)
    post = service.get_by_id(post_id)
    if post.status != "published":
        is_owner = current_user is not None and (
            post.user_id == current_user.id or current_user.role == "admin"
        )
        if not is_owner:
            from app.core.exceptions import NotFoundException
            # 不泄露草稿存在性，返回 404 与"不存在"一致
            raise NotFoundException("Post not found")
    return post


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
