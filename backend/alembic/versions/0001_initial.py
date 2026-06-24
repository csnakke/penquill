"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-11 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- enums ---
    project_status = postgresql.ENUM(
        "draft", "in_progress", "review", "final", name="project_status_enum", create_type=False
    )
    finding_severity = postgresql.ENUM(
        "critical", "high", "medium", "low", "info", name="finding_severity_enum", create_type=False
    )
    finding_status = postgresql.ENUM(
        "draft", "verified", "final", name="finding_status_enum", create_type=False
    )
    report_format = postgresql.ENUM(
        "docx", "pdf", name="report_format_enum", create_type=False
    )
    export_format = postgresql.ENUM(
        "docx", "pdf", name="export_format_enum", create_type=False
    )
    ai_provider = postgresql.ENUM(
        "claude", "openai", name="ai_provider_enum", create_type=False
    )

    op.execute("CREATE TYPE project_status_enum AS ENUM ('draft', 'in_progress', 'review', 'final')")
    op.execute("CREATE TYPE finding_severity_enum AS ENUM ('critical', 'high', 'medium', 'low', 'info')")
    op.execute("CREATE TYPE finding_status_enum AS ENUM ('draft', 'verified', 'final')")
    op.execute("CREATE TYPE report_format_enum AS ENUM ('docx', 'pdf')")
    op.execute("CREATE TYPE export_format_enum AS ENUM ('docx', 'pdf')")
    op.execute("CREATE TYPE ai_provider_enum AS ENUM ('claude', 'openai')")

    # --- report_templates (no FK dependencies) ---
    op.create_table(
        "report_templates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("format", report_format, nullable=False),
        sa.Column("version", sa.String(32), nullable=False),
        sa.Column("path", sa.String(512), nullable=False),
        sa.Column("manifest", postgresql.JSONB(), nullable=False),
        sa.Column("is_builtin", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("preview_image_path", sa.String(512), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- users ---
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(64), unique=True, nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- projects ---
    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("client_name", sa.String(255), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("status", project_status, server_default="draft", nullable=False),
        sa.Column("scope", sa.Text(), nullable=True),
        sa.Column("executive_summary", sa.Text(), nullable=True),
        sa.Column("methodology", sa.Text(), nullable=True),
        sa.Column(
            "default_docx_template_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_templates.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "default_pdf_template_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_templates.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("custom_fields", postgresql.JSONB(), server_default="{}", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- findings ---
    op.create_table(
        "findings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("severity", finding_severity, nullable=False),
        sa.Column("cvss_vector", sa.String(128), nullable=True),
        sa.Column("cvss_score", sa.Numeric(3, 1), nullable=True),
        sa.Column("cvss_version", sa.String(8), server_default="3.1", nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("impact", sa.Text(), nullable=True),
        sa.Column("steps_to_reproduce", sa.Text(), nullable=True),
        sa.Column("recommendation", sa.Text(), nullable=True),
        sa.Column("references", sa.Text(), nullable=True),
        sa.Column("affected_assets", postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column("status", finding_status, server_default="draft", nullable=False),
        sa.Column("order_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column("custom_fields", postgresql.JSONB(), server_default="{}", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- finding_templates ---
    op.create_table(
        "finding_templates",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("severity", finding_severity, nullable=False),
        sa.Column("cvss_vector", sa.String(128), nullable=True),
        sa.Column("cvss_score", sa.Numeric(3, 1), nullable=True),
        sa.Column("cvss_version", sa.String(8), server_default="3.1", nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("impact", sa.Text(), nullable=True),
        sa.Column("steps_to_reproduce", sa.Text(), nullable=True),
        sa.Column("recommendation", sa.Text(), nullable=True),
        sa.Column("references", sa.Text(), nullable=True),
        sa.Column("affected_assets", postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column("status", finding_status, server_default="draft", nullable=False),
        sa.Column("order_index", sa.Integer(), server_default="0", nullable=False),
        sa.Column("tags", postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column("custom_fields", postgresql.JSONB(), server_default="{}", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- assets ---
    op.create_table(
        "assets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("path", sa.String(512), nullable=False),
        sa.Column("mime_type", sa.String(64), nullable=True),
        sa.Column("size_bytes", sa.BigInteger(), nullable=True),
        sa.Column(
            "finding_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("findings.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("caption", sa.String(512), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- brandings ---
    op.create_table(
        "brandings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "logo_asset_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assets.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("primary_color", sa.String(7), server_default="#1a3a5c", nullable=False),
        sa.Column("secondary_color", sa.String(7), server_default="#4a90a4", nullable=False),
        sa.Column("footer_text", sa.String(255), nullable=True),
        sa.Column("classification", sa.String(64), nullable=True),
        sa.Column("header_text", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("project_id", name="uq_branding_project"),
    )

    # --- export_logs ---
    op.create_table(
        "export_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "template_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("report_templates.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("template_version", sa.String(32), nullable=True),
        sa.Column("format", export_format, nullable=False),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("file_size_bytes", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # --- app_settings ---
    op.create_table(
        "app_settings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("ai_provider", ai_provider, server_default="claude", nullable=False),
        sa.Column("ai_model_claude", sa.String(64), server_default="claude-sonnet-4-5", nullable=False),
        sa.Column("ai_model_openai", sa.String(64), server_default="gpt-4o", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    # indexes
    op.create_index("ix_findings_project_id", "findings", ["project_id"])
    op.create_index("ix_findings_severity", "findings", ["severity"])
    op.create_index("ix_findings_order_index", "findings", ["project_id", "order_index"])
    op.create_index("ix_assets_finding_id", "assets", ["finding_id"])
    op.create_index("ix_assets_project_id", "assets", ["project_id"])
    op.create_index("ix_export_logs_project_id", "export_logs", ["project_id"])
    op.create_index("ix_report_templates_format", "report_templates", ["format"])


def downgrade() -> None:
    op.drop_table("app_settings")
    op.drop_table("export_logs")
    op.drop_table("brandings")
    op.drop_table("assets")
    op.drop_table("finding_templates")
    op.drop_table("findings")
    op.drop_table("projects")
    op.drop_table("users")
    op.drop_table("report_templates")

    op.execute("DROP TYPE IF EXISTS ai_provider_enum")
    op.execute("DROP TYPE IF EXISTS export_format_enum")
    op.execute("DROP TYPE IF EXISTS report_format_enum")
    op.execute("DROP TYPE IF EXISTS finding_status_enum")
    op.execute("DROP TYPE IF EXISTS finding_severity_enum")
    op.execute("DROP TYPE IF EXISTS project_status_enum")
