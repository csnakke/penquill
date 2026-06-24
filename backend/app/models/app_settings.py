import uuid
from sqlalchemy import String, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.database import Base


class AppSettings(Base):
    __tablename__ = "app_settings"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    ai_provider: Mapped[str] = mapped_column(
        SAEnum("claude", "openai", name="ai_provider_enum"),
        default="claude",
        server_default="claude",
        nullable=False,
    )
    ai_model_claude: Mapped[str] = mapped_column(
        String(64), default="claude-sonnet-4-5", server_default="claude-sonnet-4-5"
    )
    ai_model_openai: Mapped[str] = mapped_column(
        String(64), default="gpt-4o", server_default="gpt-4o"
    )
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
