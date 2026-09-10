"""Authentication API routes."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.user import UserCreate, UserLogin, UserOut, TokenResponse
from app.services.user_service import UserService

router = APIRouter()


class RefreshRequest(BaseModel):
    """Refresh token 通过请求体传递——放在 URL query 会进访问日志/代理日志/浏览器历史。"""
    refresh_token: str


@router.post("/register", response_model=UserOut, status_code=201)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    service = UserService(db)
    return service.register(user_in)


@router.post("/login", response_model=TokenResponse)
def login(login_in: UserLogin, db: Session = Depends(get_db)):
    """Login and get JWT tokens."""
    service = UserService(db)
    return service.login(login_in)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: RefreshRequest, db: Session = Depends(get_db)):
    """Refresh access token (refresh_token in request body)."""
    from app.core.security import verify_token, create_access_token, create_refresh_token
    from app.repositories.user_repository import UserRepository
    from app.core.exceptions import UnauthorizedException

    payload = verify_token(body.refresh_token, expected_type="refresh")
    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise UnauthorizedException("Invalid token payload")

    repo = UserRepository(db)
    user = repo.get_user_by_id(user_id)
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return {
        "access_token": create_access_token({"sub": str(user.id)}),
        "refresh_token": create_refresh_token({"sub": str(user.id)}),
        "user": user,
    }
