from sqlalchemy import CheckConstraint, Date, DateTime, Integer, Numeric, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class HealthSnapshot(Base):
    __tablename__ = "health_snapshot"
    __table_args__ = (
        UniqueConstraint("snapshot_date", "company_pid", name="uq_health_snapshot_month_company"),
        CheckConstraint("EXTRACT(DAY FROM snapshot_date) = 1", name="ck_health_snapshot_month_start"),
        CheckConstraint("tenure_days IS NULL OR tenure_days >= 0", name="ck_health_snapshot_tenure_nonnegative"),
        CheckConstraint("data_flags >= 0 AND data_flags <= 31", name="ck_health_snapshot_data_flags"),
        {"schema": "calib"},
    )

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    org_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    site_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    snapshot_date: Mapped[Date] = mapped_column(Date, nullable=False)
    company_pid: Mapped[UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    site_code: Mapped[str] = mapped_column(String(64), nullable=False)
    industry_code: Mapped[str | None] = mapped_column(String(16))
    stage: Mapped[str | None] = mapped_column(String(64))
    membership_level: Mapped[str | None] = mapped_column(String(64))
    tenure_days: Mapped[int | None] = mapped_column(Integer)
    days_to_expiry: Mapped[int | None] = mapped_column(Integer)
    event_raw: Mapped[int | None] = mapped_column(Integer)
    interaction_raw: Mapped[int | None] = mapped_column(Integer)
    resource_raw: Mapped[int | None] = mapped_column(Integer)
    opportunity_raw: Mapped[int | None] = mapped_column(Integer)
    space_raw: Mapped[float | None] = mapped_column(Numeric(10, 2))
    event_score: Mapped[int | None] = mapped_column(Integer)
    interaction_score: Mapped[int | None] = mapped_column(Integer)
    resource_score: Mapped[int | None] = mapped_column(Integer)
    opportunity_score: Mapped[int | None] = mapped_column(Integer)
    space_score: Mapped[int | None] = mapped_column(Integer)
    health_score: Mapped[int | None] = mapped_column(Integer)
    lifecycle_state: Mapped[str | None] = mapped_column(String(32))
    weight_version: Mapped[str | None] = mapped_column(String(64))
    data_flags: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    created_by: Mapped[UUID | None] = mapped_column(UUID(as_uuid=True))
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=text("now()"))
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
