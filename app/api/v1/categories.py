"""Category API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from app.services.category_service import CategoryService
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=CategoryOut, status_code=201)
def create_category(
    category_in: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new category (authenticated)."""
    service = CategoryService(db)
    return service.create_category(category_in)


@router.get("/", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    """List all categories."""
    service = CategoryService(db)
    return service.list_categories()


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get category by ID."""
    service = CategoryService(db)
    return service.get_by_id(category_id)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int,
    category_in: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a category (authenticated)."""
    service = CategoryService(db)
    return service.update_category(category_id, category_in)


@router.delete("/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a category (authenticated)."""
    service = CategoryService(db)
    service.delete_category(category_id)