"""User repository for database operations."""

from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user: UserCreate) -> User:
        """Create a new user."""
        hashed_password = get_password_hash(user.password)
        user = User(email=user.email, username=user.username, password_hash=hashed_password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user_by_id(self, user_id: int) -> User:
        """Get a user by ID."""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> User:
        """Get a user by email."""
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_username(self, username: str) -> User:
        """Get a user by username."""
        return self.db.query(User).filter(User.username == username).first()

    def update_user(self, user_id: int, user: UserUpdate) -> User:
        """Update a user profile.

        只更新 UserUpdate 实际携带的字段（exclude_unset 语义）；
        值为 None 或空串表示"清空该字段"，显式支持（修复原实现访问
        schema 上不存在的 email/username 属性导致 PUT /users/me 必然 500）。
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return None
        updates = user.model_dump(exclude_unset=True)
        for field, value in updates.items():
            if hasattr(db_user, field):
                setattr(db_user, field, value)
        self.db.commit()
        return db_user

    def get_all_users(self) -> list[User]:
        """Get all users."""
        return self.db.query(User).all()

    def delete_user(self, user_id: int) -> None:
        """Delete a user."""
        db_user = self.get_user_by_id(user_id)
        if db_user:
            self.db.delete(db_user)
            self.db.commit()