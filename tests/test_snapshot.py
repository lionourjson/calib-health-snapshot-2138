from datetime import date

import pytest

from app.calib.features.snapshot import FLAG_BITS, missing_flags
from app.calib.features.standardize import scale_count, scale_hours
from scripts.validate_schema import SENSITIVE, documented_fields


def test_standardization_bounds_and_missing():
    assert scale_count(0, cap=10) == 0
    assert scale_count(5, cap=10) == 50
    assert scale_count(20, cap=10) == 100
    assert scale_hours(None, cap=10) is None
    with pytest.raises(ValueError):
        scale_count(-1, cap=10)


def test_missing_flag_bits_match_raw_features():
    assert FLAG_BITS == {"event_raw": 1, "interaction_raw": 2, "resource_raw": 4,
                         "opportunity_raw": 8, "space_raw": 16}
    assert missing_flags({"event_raw": None, "interaction_raw": 0}) == 1 | 4 | 8 | 16


def test_month_start_helper_shape():
    from scripts.build_snapshot import month_start
    assert month_start(date(2026, 12, 3)) == date(2026, 12, 1)


def test_dictionary_covers_unique_fields_and_sensitive_names_absent():
    fields = documented_fields()
    assert len(fields) == 29
    assert len(fields) == len(set(fields))
    assert not [field for field in fields if SENSITIVE.search(field)]


def test_database_table_metadata_matches_dictionary():
    from app.calib.models import HealthSnapshot
    assert list(HealthSnapshot.__table__.columns.keys()) == documented_fields()
