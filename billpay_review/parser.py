"""CSV loading and parsing utilities for the Clara BillPay Mexico case study.

Uses only the Python 3.9+ standard library so the tool runs completely offline.
"""

from __future__ import annotations

import csv
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


def parse_datetime(value: Optional[str]) -> Optional[datetime]:
    """Parse ISO-like date or datetime strings into naive local datetime.

    Supports formats such as:
    - '2026-04-15'
    - '2026-04-15 14:30:00'
    - '2026-04-15T14:30:00'
    - '2026-04-15T14:30:00Z'
    - '2026-04-15 14:30:00-06:00'
    """
    if value is None:
        return None
    raw = value.strip()
    if not raw:
        return None

    # Strip trailing Z or timezone offset if present (all packet timestamps are Mexico City cut).
    if raw.endswith("Z"):
        raw = raw[:-1]
    if len(raw) >= 6 and raw[-3] == ":" and raw[-6] in ("+", "-"):
        raw = raw[:-6]

    if len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
        d = date.fromisoformat(raw)
        return datetime(d.year, d.month, d.day, 0, 0, 0)

    normalized = raw.replace(" ", "T")
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
            try:
                return datetime.strptime(raw, fmt)
            except ValueError:
                continue
        raise ValueError(f"Unrecognized datetime format: {value!r}")


def parse_date(value: Optional[str]) -> Optional[date]:
    """Parse a date or datetime string into a calendar date."""
    dt = parse_datetime(value)
    return dt.date() if dt is not None else None


def parse_year_month(value: Optional[str]) -> Optional[Tuple[int, int]]:
    """Parse month representations like '2026-04' or '2026-04-01' into (year, month)."""
    if value is None:
        return None
    raw = value.strip()
    if not raw:
        return None
    if len(raw) == 7 and raw[4] == "-":
        return int(raw[:4]), int(raw[5:7])
    d = parse_date(raw)
    if d is None:
        return None
    return d.year, d.month


def parse_decimal(value: Optional[str], default: Decimal = Decimal("0")) -> Decimal:
    """Parse a numeric string into Decimal cleanly."""
    if value is None:
        return default
    raw = value.strip()
    if not raw:
        return default
    return Decimal(raw)


def read_csv_rows(path: Path) -> List[Dict[str, str]]:
    """Read a UTF-8 (with optional BOM) CSV file into a list of dicts."""
    if not path.is_file():
        raise FileNotFoundError(f"Required CSV file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def pick_month_field(fieldnames: Iterable[str]) -> str:
    """Identify the calendar month column in monthly_economics.csv."""
    names = list(fieldnames)
    candidates = ("month", "calendar_month", "year_month", "period_month", "period")
    for candidate in candidates:
        if candidate in names:
            return candidate
    raise KeyError(
        f"Could not locate month column in monthly_economics.csv; found columns: {names}"
    )
