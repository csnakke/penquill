from typing import Generator

from fastapi import Depends
from app.config import Settings, get_settings
from app.database import SessionLocal
from app.models.user import User
from sqlalchemy.orm import Session


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Return the single local user — no auth required."""
    return db.query(User).first()


def get_settings_dep() -> Settings:
    """Return the application settings."""
    return get_settings()
