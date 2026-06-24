import uuid
from sqlalchemy import String, Text, Integer, DateTime, Enum as SAEnum, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB, ARRAY
from app.database import Base


class FindingTemplate(Base):
    __tablename__ = "finding_templates"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    severity: Mapped[str] = mapped_column(
        SAEnum("critical", "high", "medium", "low", "info", name="finding_severity_enum"),
        nullable=False,
    )
    cvss_vector: Mapped[str | None] = mapped_column(String(128), nullable=True)
    cvss_score: Mapped[object | None] = mapped_column(Numeric(3, 1), nullable=True)
    cvss_version: Mapped[str] = mapped_column(String(8), default="3.1", server_default="3.1")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    impact: Mapped[str | None] = mapped_column(Text, nullable=True)
    steps_to_reproduce: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    references: Mapped[str | None] = mapped_column(Text, nullable=True)
    affected_assets: Mapped[list | None] = mapped_column(ARRAY(String), nullable=True)
    status: Mapped[str] = mapped_column(
        SAEnum("draft", "verified", "final", "vulnerable", "fixed", name="finding_status_enum"),
        nullable=False,
        default="vulnerable",
        server_default="vulnerable",
    )
    order_index: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    custom_fields: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")
    tags: Mapped[list | None] = mapped_column(ARRAY(String), nullable=True)
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
