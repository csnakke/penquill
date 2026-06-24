"""
Startup initialization script:
- Creates the admin user if none exists
- Loads built-in templates if none exist
"""
import logging

from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password

logger = logging.getLogger(__name__)


def init_db() -> None:
    """Run all startup initialization tasks."""
    db: Session = SessionLocal()
    try:
        _create_admin_user(db)
        _load_builtin_templates(db)
    finally:
        db.close()


def _create_admin_user(db: Session) -> None:
    """Create the admin user from env vars if no users exist."""
    existing = db.query(User).first()
    if existing:
        logger.info("Users already exist, skipping admin creation")
        return

    admin_username = settings.admin_user
    admin_password = settings.admin_password

    if not admin_username or not admin_password:
        logger.warning("ADMIN_USER or ADMIN_PASSWORD not set, skipping admin creation")
        return

    admin = User(
        username=admin_username,
        password_hash=hash_password(admin_password),
        is_active=True,
    )
    db.add(admin)
    db.commit()
    logger.info(f"Created admin user: {admin_username!r}")


def _load_builtin_templates(db: Session) -> None:
    """Load built-in report templates if none exist in the database."""
    try:
        from app.services.template_service import load_builtin_templates
        load_builtin_templates(db)
        logger.info("Built-in templates loaded (or already present)")
    except Exception as e:
        logger.warning(f"Failed to load built-in templates: {e}")


if __name__ == "__main__":
    logging.basicConfig(level="INFO")
    init_db()
    logger.info("Database initialization complete")
