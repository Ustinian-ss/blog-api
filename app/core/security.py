"""JWT authentication and password hashing utilities."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, Header
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import get_settings
from app.dependencies import get_db
from app.models.user import User
from app.core.exceptions import UnauthorizedException, ForbiddenException

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    expire = _utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    expire = _utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def verify_token(token: str, expected_type: str = "access") -> dict:
    """Verify a JWT token and return its payload."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != expected_type:
            raise UnauthorizedException("Invalid token type")
        return payload
    except JWTError:
        raise UnauthorizedException("Invalid or expired token")


def _extract_user_id(payload: dict) -> int:
    """Defensively parse the "sub" claim into a user id (raises 401 on garbage)."""
    sub = payload.get("sub")
    try:
        return int(sub)
    except (TypeError, ValueError):
        raise UnauthorizedException("Invalid token payload")


def _parse_authorization(authorization: Optional[str]) -> str:
    """Validate the Authorization header (None-friendly: raises 401, not 422)."""
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException(
            "Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return authorization[len("Bearer "):]


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    """Dependency to get the current authenticated user from JWT token."""
    token = _parse_authorization(authorization)
    payload = verify_token(token, expected_type="access")
    user_id = _extract_user_id(payload)

    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return user


async def get_current_user_optional(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Like get_current_user, but yields None when no/invalid credentials.

    Used by endpoints that allow anonymous access but behave differently for
    authenticated users (e.g. draft visibility on post detail).
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization[len("Bearer "):]
    try:
        payload = verify_token(token, expected_type="access")
        user_id = _extract_user_id(payload)
    except UnauthorizedException:
        return None
    user = db.query(User).filter(User.id == user_id).first()
    return user if user and user.is_active else None


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency that requires the current user to be an admin."""
    if current_user.role != "admin":
        raise ForbiddenException("Admin privileges required")
    return current_user
