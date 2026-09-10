"""Category Pydantic schemas."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class CategoryBase(BaseModel):
    name: str = Field(..., max_length=50)
    slug: str = Field(..., max_length=80)
    description: Optional[str] = None
    parent_id: Optional[int] = None
    order: int = 0


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    slug: Optional[str] = Field(None, max_length=80)
    description: Optional[str] = None
    parent_id: Optional[int] = None
    order: Optional[int] = None


class CategoryOut(CategoryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    children: List["CategoryOut"] = []

    @field_validator("children", mode="before")
    @classmethod
    def validate_children(cls, v):
        return v or []

    class Config:
        from_attributes = True
