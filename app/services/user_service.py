"""User service for business logic."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, UserLogin
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from app.core.exceptions import ConflictException, UnauthorizedException, NotFoundException


class UserService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, user_in: UserCreate) -> User:
        """Register a new user."""
        # Check duplicates
        if self.repo.get_user_by_email(user_in.email):
            raise ConflictException("Email already registered")
        if self.repo.get_user_by_username(user_in.username):
            raise ConflictException("Username already taken")
        return self.repo.create_user(user_in)

    def login(self, login_in: UserLogin) -> dict:
        """Authenticate user and return tokens."""
        user = self.repo.get_user_by_username(login_in.username)
        if not user or not verify_password(login_in.password, user.password_hash):
            raise UnauthorizedException("Invalid username or password")

        # Update last login
        user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
        self.repo.db.commit()

        return {
            "access_token": create_access_token({"sub": str(user.id)}),
            "refresh_token": create_refresh_token({"sub": str(user.id)}),
            "user": user,
        }

    def get_by_id(self, user_id: int) -> User:
        """Get user by ID."""
        user = self.repo.get_user_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return user

    def update_profile(self, user_id: int, user_in: UserUpdate) -> User:
        """Update user profile."""
        user = self.repo.update_user(user_id, user_in)
        if not user:
            raise NotFoundException("User not found")
        return user

    def list_users(self) -> list[User]:
        """Get all users."""
        return self.repo.get_all_users()