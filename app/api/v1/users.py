"""User management API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.user import UserOut, UserPublic, UserUpdate
from app.services.user_service import UserService
from app.core.security import get_current_user, require_admin
from app.models.user import User

router = APIRouter()


@router.get("/me", response_model=UserOut)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile."""
    return current_user


@router.put("/me", response_model=UserOut)
def update_current_user_profile(
    user_in: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update current user profile."""
    service = UserService(db)
    return service.update_profile(current_user.id, user_in)


@router.get("/", response_model=list[UserOut])
def list_users(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """List all users (admin only) — 防止任意注册用户枚举全站用户与邮箱。"""
    service = UserService(db)
    return service.list_users()


@router.get("/{user_id}", response_model=UserPublic)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get public profile of a user by ID（不含 email 等隐私字段）。"""
    service = UserService(db)
    return service.get_by_id(user_id)
