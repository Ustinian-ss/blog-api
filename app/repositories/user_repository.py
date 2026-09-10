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
        """Update a user."""
        db_user = self.get_user_by_id(user_id)
        if db_user:
            db_user.email = user.email if user.email else db_user.email
            db_user.username = user.username if user.username else db_user.username
            db_user.display_name = user.display_name if user.display_name else db_user.display_name
            db_user.bio = user.bio if user.bio else db_user.bio
            db_user.avatar_url = user.avatar_url if user.avatar_url else db_user.avatar_url
            self.db.commit()
            return db_user
        return None

    def get_all_users(self) -> list[User]:
        """Get all users."""
        return self.db.query(User).all()

    def delete_user(self, user_id: int) -> None:
        """Delete a user."""
        db_user = self.get_user_by_id(user_id)
        if db_user:
            self.db.delete(db_user)
            self.db.commit()