from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.models.user import User
from app.schemas.auth import UserRegister, UserLogin
from app.services.auth_service import AuthService

logger = logging.getLogger("user_service")


class UserService:
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Fetch a user by email."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Fetch a user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def register_user(db: Session, user_in: UserRegister) -> Optional[User]:
        """Register a new user with email and password."""
        # Check if user already exists
        existing_user = UserService.get_user_by_email(db, user_in.email)
        if existing_user:
            logger.warning(f"User with email {user_in.email} already exists.")
            return None

        # Hash password and create user
        hashed_password = AuthService.hash_password(user_in.password)
        db_user = User(
            email=user_in.email,
            hashed_password=hashed_password,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"User registered: {user_in.email}")
        return db_user

    @staticmethod
    def authenticate_user(db: Session, user_in: UserLogin) -> Optional[User]:
        """Authenticate a user by email and password."""
        user = UserService.get_user_by_email(db, user_in.email)
        if not user:
            logger.warning(f"User not found: {user_in.email}")
            return None

        if not AuthService.verify_password(user_in.password, user.hashed_password):
            logger.warning(f"Invalid password for user: {user_in.email}")
            return None

        logger.info(f"User authenticated: {user_in.email}")
        return user
