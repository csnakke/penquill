import uuid
from sqlalchemy import String, Text, Date, DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    start_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        SAEnum("draft", "in_progress", "review", "final", name="project_status_enum"),
        default="draft",
        server_default="draft",
        nullable=False,
    )
    scope: Mapped[str | None] = mapped_column(Text, nullable=True)
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    methodology: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_docx_template_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("report_templates.id", ondelete="SET NULL"),
        nullable=True,
    )
    default_pdf_template_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("report_templates.id", ondelete="SET NULL"),
        nullable=True,
    )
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

    findings: Mapped[list] = relationship(
        "Finding", back_populates="project", cascade="all, delete-orphan"
    )
    branding: Mapped[object | None] = relationship(
        "Branding", back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    export_logs: Mapped[list] = relationship(
        "ExportLog", back_populates="project", cascade="all, delete-orphan"
    )
    assets: Mapped[list] = relationship(
        "Asset", back_populates="project", cascade="all, delete-orphan",
        foreign_keys="Asset.project_id",
    )
