"""Build a synthetic monthly snapshot row; source adapters are intentionally stubbed."""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, text

from app.calib.features.snapshot import missing_flags
from app.calib.features.standardize import scale_count, scale_hours


def month_start(value: date) -> date:
    return value.replace(day=1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", help="write one wholly synthetic demonstration row")
    args = parser.parse_args()
    if not args.sample:
        parser.error("only --sample is available until the CRM source adapter is connected")
    url = os.getenv("DATABASE_URL")
    if not url:
        parser.error("DATABASE_URL must point to the migrated PostgreSQL database")

    today = date.today()
    snapshot_date = month_start(today)
    raw = {"event_raw": 4, "interaction_raw": 3, "resource_raw": 7, "opportunity_raw": 1, "space_raw": 6.5}
    scores = {
        "event_score": scale_count(raw["event_raw"], cap=20),
        "interaction_score": scale_count(raw["interaction_raw"], cap=20),
        "resource_score": scale_count(raw["resource_raw"], cap=30),
        "opportunity_score": scale_count(raw["opportunity_raw"], cap=10),
        "space_score": scale_hours(raw["space_raw"], cap=40),
    }
    payload = {
        "org_id": uuid5(NAMESPACE_URL, "synthetic-org"),
        "site_id": uuid5(NAMESPACE_URL, "synthetic-site"),
        "snapshot_date": snapshot_date,
        "company_pid": uuid5(NAMESPACE_URL, "synthetic-company-pseudonym-001"),
        "site_code": "SAMPLE-01",
        "industry_code": "I64",
        "stage": "growth",
        "membership_level": "standard",
        "tenure_days": 365,
        "days_to_expiry": 120,
        **raw,
        **scores,
        "health_score": None,
        "lifecycle_state": "active",
        "weight_version": None,
        "data_flags": missing_flags(raw),
    }
    statement = text("""INSERT INTO calib.health_snapshot
      (org_id, site_id, snapshot_date, company_pid, site_code, industry_code, stage, membership_level,
       tenure_days, days_to_expiry, event_raw, interaction_raw, resource_raw, opportunity_raw, space_raw,
       event_score, interaction_score, resource_score, opportunity_score, space_score, health_score,
       lifecycle_state, weight_version, data_flags)
      VALUES (:org_id, :site_id, :snapshot_date, :company_pid, :site_code, :industry_code, :stage,
       :membership_level, :tenure_days, :days_to_expiry, :event_raw, :interaction_raw, :resource_raw,
       :opportunity_raw, :space_raw, :event_score, :interaction_score, :resource_score, :opportunity_score,
       :space_score, :health_score, :lifecycle_state, :weight_version, :data_flags)
      ON CONFLICT (snapshot_date, company_pid) DO NOTHING""")
    with create_engine(url).begin() as connection:
        result = connection.execute(statement, payload)
    print(f"PASS: synthetic monthly snapshot for {snapshot_date}; inserted={result.rowcount == 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
