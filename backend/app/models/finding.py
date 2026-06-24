import uuid
from sqlalchemy import String, Text, Integer, DateTime, Enum as SAEnum, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB, ARRAY
from app.database import Base


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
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
        default="vulnerable",
        server_default="vulnerable",
        nullable=False,
    )
    order_index: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    custom_fields: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    template_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("finding_templates.id", ondelete="SET NULL"),
        nullable=True,
    )

    project: Mapped[object] = relationship("Project", back_populates="findings")
    assets: Mapped[list] = relationship(
        "Asset", back_populates="finding", cascade="all, delete-orphan",
        foreign_keys="Asset.finding_id",
    )
