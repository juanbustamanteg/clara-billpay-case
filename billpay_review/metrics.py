"""Deterministic computation of company_review.csv per Annex 1.

Rules (cut = Monday 6 July 2026, 09:00 Mexico City; data up to 5 July 2026 23:59:59):
1. retention_state (first matching rule in exact order):
   (1) IMMATURE: activated_at >= 2026-01-08 00:00:00
   (2) ACTIVE: at least one SETTLED payment with created_at in
       [2026-05-01 00:00:00, 2026-07-05 23:59:59]
   (3) INSUFFICIENT_DATA: some calendar day in [2026-04-01, 2026-06-30]
       is not inside a COMPLETE period of data_coverage.csv (inclusive endpoints)
   (4) NOT_DUE: fewer than two of {2026-04, 2026-05, 2026-06} have >= 1
       obligation with due_at in that month
   (5) LAPSED: everything else
2. billpay_share_3m:
   Among obligations with due_at in [2026-04-01, 2026-06-30] and
   settled_channel in {BILLPAY, OUTSIDE}:
   sum(amount_mxn where BILLPAY) / sum(amount_mxn where BILLPAY or OUTSIDE).
   Three decimals; empty string if none.
3. not_auto_matched_share_3m:
   Among SETTLED payments with created_at in [2026-04-01 00:00:00, 2026-06-30 23:59:59]:
   share of payments with no AUTO allocation in payment_allocations.csv.
   Counted by payments, not by amount. Three decimals; empty string if none.
4. contribution_3m_mxn:
   Sum of contribution_mxn in monthly_economics.csv for April, May, June 2026.
   Two decimals.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Set, Tuple

from .parser import (
    parse_date,
    parse_datetime,
    parse_decimal,
    parse_year_month,
    pick_month_field,
    read_csv_rows,
)

# Exact Annex 1 boundaries (half-open upper bounds safely include fractional seconds)
IMMATURE_CUTOFF = datetime(2026, 1, 8, 0, 0, 0)
ACTIVE_START = datetime(2026, 5, 1, 0, 0, 0)
ACTIVE_END_EXCLUSIVE = datetime(2026, 7, 6, 0, 0, 0)

Q2_START_DATE = date(2026, 4, 1)
Q2_END_DATE = date(2026, 6, 30)
CUT_END_DATE = date(2026, 7, 5)
Q2_START_DT = datetime(2026, 4, 1, 0, 0, 0)
Q2_END_EXCLUSIVE = datetime(2026, 7, 1, 0, 0, 0)
Q2_MONTHS: Set[Tuple[int, int]] = {(2026, 4), (2026, 5), (2026, 6)}
Q2_TOTAL_DAYS = (Q2_END_DATE - Q2_START_DATE).days + 1  # 91 days

REVIEW_COLUMNS = [
    "company_id",
    "retention_state",
    "billpay_share_3m",
    "not_auto_matched_share_3m",
    "contribution_3m_mxn",
]

REQUIRED_FILES = [
    "companies.csv",
    "obligations.csv",
    "payments.csv",
    "payment_allocations.csv",
    "matching_sessions.csv",
    "data_coverage.csv",
    "monthly_economics.csv",
    "dashboard_snapshot.csv",
]


def _fmt_share(numerator: Decimal, denominator: Decimal) -> str:
    if denominator == 0:
        return ""
    val = (numerator / denominator).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    return f"{val:.3f}"


def _fmt_mxn(amount: Decimal) -> str:
    val = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{val:.2f}"


def validate_data_dir(data_dir: Path) -> None:
    """Ensure all eight expected CSV files exist in data_dir."""
    missing = [name for name in REQUIRED_FILES if not (data_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing required CSV file(s) in {data_dir}: {', '.join(missing)}"
        )


def compute_company_review(data_dir: Path) -> List[Dict[str, str]]:
    """Read the eight CSV files from data_dir and compute the 5-column review rows."""
    validate_data_dir(data_dir)

    companies = read_csv_rows(data_dir / "companies.csv")
    obligations = read_csv_rows(data_dir / "obligations.csv")
    payments = read_csv_rows(data_dir / "payments.csv")
    allocations = read_csv_rows(data_dir / "payment_allocations.csv")
    coverage = read_csv_rows(data_dir / "data_coverage.csv")
    economics = read_csv_rows(data_dir / "monthly_economics.csv")

    # 1. Index payments with at least one AUTO allocation (uses packet as of cut, even if linked in July).
    auto_allocated_payments: Set[str] = set()
    for row in allocations:
        method = (row.get("method") or "").strip().upper()
        if method == "AUTO":
            pid = (row.get("payment_id") or "").strip()
            if pid:
                auto_allocated_payments.add(pid)

    # 2. Scan payments for ACTIVE window and Q2 not_auto_matched_share_3m.
    active_companies: Set[str] = set()
    q2_settled_count: Dict[str, int] = defaultdict(int)
    q2_not_auto_count: Dict[str, int] = defaultdict(int)

    for row in payments:
        status = (row.get("status") or "").strip().upper()
        if status != "SETTLED":
            continue
        cid = (row.get("company_id") or "").strip()
        pid = (row.get("payment_id") or "").strip()
        created_at = parse_datetime(row.get("created_at"))
        if not cid or created_at is None:
            continue

        if ACTIVE_START <= created_at < ACTIVE_END_EXCLUSIVE:
            active_companies.add(cid)

        if Q2_START_DT <= created_at < Q2_END_EXCLUSIVE:
            q2_settled_count[cid] += 1
            if pid not in auto_allocated_payments:
                q2_not_auto_count[cid] += 1

    # 3. Scan data_coverage for COMPLETE days within [2026-04-01, 2026-06-30].
    complete_days_by_company: Dict[str, Set[date]] = defaultdict(set)
    for row in coverage:
        status = (row.get("status") or "").strip().upper()
        if status != "COMPLETE":
            continue
        cid = (row.get("company_id") or "").strip()
        start = parse_date(row.get("period_start"))
        raw_end = (row.get("period_end") or "").strip()
        end = parse_date(raw_end) if raw_end else CUT_END_DATE
        if not cid or start is None or end is None:
            continue

        clipped_start = max(start, Q2_START_DATE)
        clipped_end = min(end, Q2_END_DATE)
        if clipped_start <= clipped_end:
            day = clipped_start
            days_set = complete_days_by_company[cid]
            while day <= clipped_end:
                days_set.add(day)
                day += timedelta(days=1)

    # 4. Scan obligations for Q2 due months (NOT_DUE rule) and billpay_share_3m.
    due_months_by_company: Dict[str, Set[Tuple[int, int]]] = defaultdict(set)
    billpay_amt_q2: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    total_settled_amt_q2: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for row in obligations:
        cid = (row.get("company_id") or "").strip()
        due_date = parse_date(row.get("due_at"))
        if not cid or due_date is None:
            continue

        if Q2_START_DATE <= due_date <= Q2_END_DATE:
            due_months_by_company[cid].add((due_date.year, due_date.month))

            channel = (row.get("settled_channel") or "").strip().upper()
            if channel in ("BILLPAY", "OUTSIDE"):
                amt = parse_decimal(row.get("amount_mxn"))
                total_settled_amt_q2[cid] += amt
                if channel == "BILLPAY":
                    billpay_amt_q2[cid] += amt

    # 5. Scan monthly_economics for April, May, June 2026 contribution_mxn.
    contribution_q2: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    if economics:
        month_field = pick_month_field(economics[0].keys())
        for row in economics:
            cid = (row.get("company_id") or "").strip()
            ym = parse_year_month(row.get(month_field))
            if cid and ym in Q2_MONTHS:
                contribution_q2[cid] += parse_decimal(row.get("contribution_mxn"))

    # 6. Assemble one row per company in companies.csv.
    output_rows: List[Dict[str, str]] = []
    for comp in companies:
        cid = (comp.get("company_id") or "").strip()
        activated_at = parse_datetime(comp.get("activated_at"))

        if activated_at is not None and activated_at >= IMMATURE_CUTOFF:
            retention_state = "IMMATURE"
        elif cid in active_companies:
            retention_state = "ACTIVE"
        elif len(complete_days_by_company.get(cid, set())) < Q2_TOTAL_DAYS:
            retention_state = "INSUFFICIENT_DATA"
        elif len(due_months_by_company.get(cid, set())) < 2:
            retention_state = "NOT_DUE"
        else:
            retention_state = "LAPSED"

        bp_share = _fmt_share(billpay_amt_q2[cid], total_settled_amt_q2[cid])

        settled_n = q2_settled_count[cid]
        not_auto_share = (
            _fmt_share(Decimal(q2_not_auto_count[cid]), Decimal(settled_n))
            if settled_n > 0
            else ""
        )

        contrib_str = _fmt_mxn(contribution_q2[cid])

        output_rows.append(
            {
                "company_id": cid,
                "retention_state": retention_state,
                "billpay_share_3m": bp_share,
                "not_auto_matched_share_3m": not_auto_share,
                "contribution_3m_mxn": contrib_str,
            }
        )

    return output_rows


def write_company_review(rows: List[Dict[str, str]], output_path: Path) -> None:
    """Write company_review.csv with exact Annex 1 headers and formatting."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=REVIEW_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
