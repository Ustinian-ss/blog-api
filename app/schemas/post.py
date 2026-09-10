"""Post Pydantic schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.schemas.tag import TagOut
from app.schemas.category import CategoryOut
from app.schemas.user import UserPublic


class PostBase(BaseModel):
    title: str = Field(..., max_length=200)
    content: str = Field(..., min_length=1)
    excerpt: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    status: str = Field(default="draft", pattern="^(draft|published)$")
    is_top: bool = False
    allow_comment: bool = True
    category_id: Optional[int] = None
    tag_ids: List[int] = []


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    excerpt: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(draft|published)$")
    is_top: Optional[bool] = None
    allow_comment: Optional[bool] = None
    category_id: Optional[int] = None
    tag_ids: Optional[List[int]] = None


class PostOut(PostBase):
    id: int
    slug: str
    content_html: Optional[str] = None
    view_count: int
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    author: UserPublic
    category: Optional[CategoryOut] = None
    tags: List[TagOut] = []
    comment_count: int = 0

    class Config:
        from_attributes = True


class PostList(BaseModel):
    items: List[PostOut]
    total: int
    page: int
    page_size: int
    total_pages: int