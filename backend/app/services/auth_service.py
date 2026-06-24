from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User
from app.utils.security import verify_password, create_access_token


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Return the User if credentials are valid, else None."""
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        return None
    if not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_token_for_user(user: User) -> str:
    """Create a JWT access token with the user's username as subject."""
    return create_access_token(data={"sub": user.username})
