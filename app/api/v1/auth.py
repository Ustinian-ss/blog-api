"""Authentication API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.schemas.user import UserCreate, UserLogin, UserOut, TokenResponse
from app.services.user_service import UserService

router = APIRouter()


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
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """Refresh access token."""
    from app.core.security import verify_token, create_access_token, create_refresh_token
    from app.repositories.user_repository import UserRepository

    payload = verify_token(refresh_token, expected_type="refresh")
    user_id = int(payload.get("sub"))
    repo = UserRepository(db)
    user = repo.get_user_by_id(user_id)
    if not user:
        from app.core.exceptions import UnauthorizedException
        raise UnauthorizedException("User not found")

    return {
        "access_token": create_access_token({"sub": str(user.id)}),
        "refresh_token": create_refresh_token({"sub": str(user.id)}),
        "user": user,
    }