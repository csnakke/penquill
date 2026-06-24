"""Change finding status enum to vulnerable/fixed

Revision ID: 0003
Revises: 0002
Create Date: 2026-05-15 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    conn = op.get_bind()
    # ADD VALUE must be committed before the new values can be used in queries
    conn.execute(sa.text("COMMIT"))
    conn.execute(sa.text("ALTER TYPE finding_status_enum ADD VALUE IF NOT EXISTS 'vulnerable'"))
    conn.execute(sa.text("ALTER TYPE finding_status_enum ADD VALUE IF NOT EXISTS 'fixed'"))
    conn.execute(sa.text("BEGIN"))
    conn.execute(sa.text("UPDATE findings SET status = 'vulnerable' WHERE status IN ('draft', 'verified')"))
    conn.execute(sa.text("UPDATE findings SET status = 'fixed' WHERE status = 'final'"))
    conn.execute(sa.text("UPDATE finding_templates SET status = 'vulnerable' WHERE status IN ('draft', 'verified')"))
    conn.execute(sa.text("UPDATE finding_templates SET status = 'fixed' WHERE status = 'final'"))
    conn.execute(sa.text("ALTER TABLE findings ALTER COLUMN status SET DEFAULT 'vulnerable'"))
    conn.execute(sa.text("ALTER TABLE finding_templates ALTER COLUMN status SET DEFAULT 'vulnerable'"))


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("UPDATE findings SET status = 'draft' WHERE status = 'vulnerable'"))
    conn.execute(sa.text("UPDATE findings SET status = 'final' WHERE status = 'fixed'"))
    conn.execute(sa.text("UPDATE finding_templates SET status = 'draft' WHERE status = 'vulnerable'"))
    conn.execute(sa.text("UPDATE finding_templates SET status = 'final' WHERE status = 'fixed'"))
    conn.execute(sa.text("ALTER TABLE findings ALTER COLUMN status SET DEFAULT 'draft'"))
    conn.execute(sa.text("ALTER TABLE finding_templates ALTER COLUMN status SET DEFAULT 'draft'"))
