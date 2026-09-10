"""Pagination utilities."""

import math
from typing import Generic, List, Optional, TypeVar

from fastapi import Query
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Query as SQLQuery

T = TypeVar("T")


class PaginationParams:
    """Pagination query parameters."""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="Page number"),
        page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    ):
        self.page = page
        self.page_size = page_size
        self.offset = (page - 1) * page_size


class PaginatedResult(BaseModel, Generic[T]):
    """Generic paginated response model."""
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    class Config:
        arbitrary_types_allowed = True


def paginate(query: SQLQuery, params: PaginationParams) -> tuple:
    """Apply pagination to an SQLAlchemy query and return (items, total)."""
    total = query.count()
    items = query.offset(params.offset).limit(params.page_size).all()
    return items, total


def calculate_total_pages(total: int, page_size: int) -> int:
    """Calculate the total number of pages."""
    return math.ceil(total / page_size) if total > 0 else 0