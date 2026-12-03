"""Snapshot feature schema and null-feature flags."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

FLAG_BITS = {
    "event_raw": 1 << 0,
    "interaction_raw": 1 << 1,
    "resource_raw": 1 << 2,
    "opportunity_raw": 1 << 3,
    "space_raw": 1 << 4,
}


@dataclass(frozen=True)
class SnapshotFeatures:
    snapshot_date: date
    company_pid: UUID
    site_code: str
    industry_code: str | None
    stage: str | None
    membership_level: str | None
    tenure_days: int | None
    days_to_expiry: int | None
    event_raw: int | None
    interaction_raw: int | None
    resource_raw: int | None
    opportunity_raw: int | None
    space_raw: float | None
    event_score: int | None
    interaction_score: int | None
    resource_score: int | None
    opportunity_score: int | None
    space_score: int | None
    health_score: int | None
    lifecycle_state: str | None
    weight_version: str | None
    data_flags: int


def missing_flags(values: dict[str, object | None]) -> int:
    return sum(bit for name, bit in FLAG_BITS.items() if values.get(name) is None)
