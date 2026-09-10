"""Comment Pydantic schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    post_id: int
    parent_id: Optional[int] = None


class CommentCreate(CommentBase):
    author_name: Optional[str] = Field(None, max_length=100)
    author_email: Optional[str] = Field(None, max_length=100)


class CommentOut(CommentBase):
    """公开输出：不包含评论者邮箱（author_email 仅入库用于管理端联络）。"""
    id: int
    is_approved: bool
    author_name: Optional[str] = None
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    replies: List["CommentOut"] = []

    class Config:
        from_attributes = True