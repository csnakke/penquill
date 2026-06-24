"""Add template_id to findings for bidirectional library sync

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-15 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "findings",
        sa.Column("template_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_findings_template_id",
        "findings", "finding_templates",
        ["template_id"], ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_findings_template_id", "findings", type_="foreignkey")
    op.drop_column("findings", "template_id")
