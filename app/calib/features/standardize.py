"""Feature scaling helpers; replace calibration parameters via the production interface."""

from __future__ import annotations


def scale_count(value: int | float | None, *, cap: float) -> int | None:
    """Scale a nonnegative count to 0..100 using a capped linear mapping."""
    if value is None:
        return None
    if value < 0 or cap <= 0:
        raise ValueError("value must be nonnegative and cap must be positive")
    return round(min(float(value), cap) * 100 / cap)


def scale_hours(value: int | float | None, *, cap: float) -> int | None:
    """Scale nonnegative usage hours to 0..100."""
    return scale_count(value, cap=cap)
