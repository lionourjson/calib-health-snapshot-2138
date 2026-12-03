"""Create calibration health snapshot."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_health_snapshot"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute("CREATE SCHEMA IF NOT EXISTS calib")
    op.create_table(
        "health_snapshot",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("org_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("company_pid", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("site_code", sa.String(64), nullable=False),
        sa.Column("industry_code", sa.String(16)),
        sa.Column("stage", sa.String(64)),
        sa.Column("membership_level", sa.String(64)),
        sa.Column("tenure_days", sa.Integer()),
        sa.Column("days_to_expiry", sa.Integer()),
        sa.Column("event_raw", sa.Integer()),
        sa.Column("interaction_raw", sa.Integer()),
        sa.Column("resource_raw", sa.Integer()),
        sa.Column("opportunity_raw", sa.Integer()),
        sa.Column("space_raw", sa.Numeric(10, 2)),
        sa.Column("event_score", sa.Integer()),
        sa.Column("interaction_score", sa.Integer()),
        sa.Column("resource_score", sa.Integer()),
        sa.Column("opportunity_score", sa.Integer()),
        sa.Column("space_score", sa.Integer()),
        sa.Column("health_score", sa.Integer()),
        sa.Column("lifecycle_state", sa.String(32)),
        sa.Column("weight_version", sa.String(64)),
        sa.Column("data_flags", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("created_by", postgresql.UUID(as_uuid=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("deleted_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("snapshot_date", "company_pid", name="uq_health_snapshot_month_company"),
        sa.CheckConstraint("EXTRACT(DAY FROM snapshot_date) = 1", name="ck_health_snapshot_month_start"),
        sa.CheckConstraint("tenure_days IS NULL OR tenure_days >= 0", name="ck_health_snapshot_tenure_nonnegative"),
        sa.CheckConstraint("data_flags >= 0 AND data_flags <= 31", name="ck_health_snapshot_data_flags"),
        schema="calib",
    )


def downgrade():
    op.drop_table("health_snapshot", schema="calib")
    op.execute("DROP SCHEMA IF EXISTS calib")
