# Calibration health snapshot

A PostgreSQL/Alembic schema and documentation for monthly calibration feature snapshots. The snapshot contains a pseudonymous company UUID and aggregate feature values; calibration consumers should read `calib.health_snapshot` only.

## Requirements and setup

Python 3.11+ and PostgreSQL 16. Install dependencies with `python -m pip install -r requirements.txt`. Set `DATABASE_URL` in the process environment to a PostgreSQL connection string, then run:

```sh
alembic upgrade head
python scripts/validate_schema.py
python scripts/build_snapshot.py --sample
pytest
```

`DATABASE_URL` must refer to a database where the migration can create the `calib` schema and `pgcrypto` extension. To roll back: `alembic downgrade base`.

## S2-CRM integration point

The CRM core object dependency is not present in this repository. `build_snapshot.py --sample` inserts one wholly synthetic row and does not query business tables. Replace the sample payload with a read-only adapter that selects only pseudonymous identifiers, enumerated dimensions and aggregate feature values from the approved CRM views. Map the source groups as follows: membership/company profile to `industry_code`, `stage`, `membership_level`, `tenure_days`, `days_to_expiry`; attendance to `event_raw`; valid interactions to `interaction_raw`; resource browse/publish/respond events to `resource_raw`; opportunity stage history to `opportunity_raw`; and space usage to `space_raw`. Keep the adapter's input pseudonymized and preserve the documented aggregation windows. Production normalization parameters and health score remain upstream-owned; the linear scaling caps in this demonstration are placeholders, not claims of equivalence to a production scoring function.

## Data and privacy boundaries

No business names, registration codes, contacts, or source rows are stored. `company_pid` must be created by a controlled pseudonymization service; this sample uses a fixed synthetic UUID. Five low bits in `data_flags` map to missing raw feature values as documented in `docs/data_dict.md`.

## Validation

`validate_schema.py` connects to `DATABASE_URL`, checks the live table column order against every documented field, verifies each field has definition/source/range/missing-value sections, and scans column names for sensitive identifiers. Pytest covers normalization bounds, null flags, month boundary and metadata/dictionary alignment.
