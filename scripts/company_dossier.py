#!/usr/bin/env python3
"""Instant single-company forensic dossier for the live panel session.

Usage (Session Block #2 — "One company we pick, and what happened to it"):
    python3 scripts/company_dossier.py --data-dir ./data --company-id CMP-10041
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Dict, List, Set

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from billpay_review.metrics import compute_company_review
from billpay_review.parser import (
    parse_date,
    parse_datetime,
    parse_decimal,
    parse_year_month,
    pick_month_field,
    read_csv_rows,
)


def print_company_dossier(data_dir: Path, company_id: str) -> int:
    review_rows = compute_company_review(data_dir)
    review_by_id = {r["company_id"]: r for r in review_rows}
    if company_id not in review_by_id:
        print(f"Company {company_id!r} not found in companies.csv.", file=sys.stderr)
        return 1

    companies = read_csv_rows(data_dir / "companies.csv")
    comp = next(c for c in companies if c["company_id"].strip() == company_id)
    rev = review_by_id[company_id]

    print(f"============================================================")
    print(f"COMPANY DOSSIER: {company_id}")
    print(f"============================================================")
    print("Profile:")
    for k, v in comp.items():
        if k != "company_id":
            print(f"  {k:<22}: {v}")
    print("\nAnnex 1 Review Row:")
    for k, v in rev.items():
        if k != "company_id":
            print(f"  {k:<28}: {v or '(empty)'}")

    # Coverage timeline
    coverage = [
        r for r in read_csv_rows(data_dir / "data_coverage.csv")
        if (r.get("company_id") or "").strip() == company_id
    ]
    print(f"\nData Coverage ({len(coverage)} period(s)):")
    for r in sorted(coverage, key=lambda x: x.get("period_start") or ""):
        print(
            f"  {r.get('period_start')} .. {r.get('period_end')} | "
            f"{r.get('status'):<12} | reason={r.get('reason') or '-'}"
        )

    # Allocations index
    alloc_by_pid: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for a in read_csv_rows(data_dir / "payment_allocations.csv"):
        alloc_by_pid[(a.get("payment_id") or "").strip()].append(a)

    # Payments summary by month
    payments = [
        r for r in read_csv_rows(data_dir / "payments.csv")
        if (r.get("company_id") or "").strip() == company_id
    ]
    print(f"\nPayments ({len(payments)} total):")
    by_month_p: Dict[str, Counter] = defaultdict(Counter)
    by_month_amt: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    origins = Counter()
    providers = Counter()
    fundings = Counter()
    for p in payments:
        dt = parse_datetime(p.get("created_at"))
        ym = f"{dt.year:04d}-{dt.month:02d}" if dt else "UNKNOWN"
        status = (p.get("status") or "").strip().upper()
        by_month_p[ym][status] += 1
        if status == "SETTLED":
            by_month_amt[ym] += parse_decimal(p.get("amount_mxn"))
            origins[(p.get("origin") or "").strip()] += 1
            providers[(p.get("provider") or "").strip()] += 1
            fundings[(p.get("funding") or "").strip()] += 1
            pid = (p.get("payment_id") or "").strip()
            methods = {(a.get("method") or "").strip().upper() for a in alloc_by_pid.get(pid, [])}
            if "AUTO" in methods:
                by_month_p[ym]["AUTO"] += 1
            elif "MANUAL" in methods:
                by_month_p[ym]["MANUAL_ONLY"] += 1
            else:
                by_month_p[ym]["UNLINKED"] += 1

    print(f"  Settled mix -> origins={dict(origins)} | providers={dict(providers)} | funding={dict(fundings)}")
    for ym in sorted(by_month_p):
        c = by_month_p[ym]
        print(
            f"  {ym}: SETTLED={c['SETTLED']:>3} (AUTO={c['AUTO']:>3}, MAN={c['MANUAL_ONLY']:>3}, UNL={c['UNLINKED']:>3}) "
            f"REJ={c['REJECTED']:>2} | amount=MXN {by_month_amt[ym]:,.2f}"
        )

    # Obligations summary by due month
    obligations = [
        r for r in read_csv_rows(data_dir / "obligations.csv")
        if (r.get("company_id") or "").strip() == company_id
    ]
    print(f"\nObligations ({len(obligations)} total, grouped by due_at month):")
    ob_by_ym: Dict[str, Counter] = defaultdict(Counter)
    ob_amt_by_ym: Dict[str, Dict[str, Decimal]] = defaultdict(lambda: defaultdict(lambda: Decimal("0")))
    for o in obligations:
        d = parse_date(o.get("due_at"))
        ym = f"{d.year:04d}-{d.month:02d}" if d else "UNKNOWN"
        ch = (o.get("settled_channel") or "UNPAID").strip().upper() or "UNPAID"
        ob_by_ym[ym][ch] += 1
        ob_amt_by_ym[ym][ch] += parse_decimal(o.get("amount_mxn"))
    for ym in sorted(ob_by_ym):
        c = ob_by_ym[ym]
        amts = ob_amt_by_ym[ym]
        print(
            f"  {ym}: BILLPAY={c['BILLPAY']:>3} (MXN {amts['BILLPAY']:>10,.2f}) | "
            f"OUTSIDE={c['OUTSIDE']:>3} (MXN {amts['OUTSIDE']:>10,.2f}) | "
            f"UNK={c['UNKNOWN']:>2} UNPAID={c['UNPAID']:>2}"
        )

    # Matching sessions
    sessions = [
        r for r in read_csv_rows(data_dir / "matching_sessions.csv")
        if (r.get("company_id") or "").strip() == company_id
    ]
    print(f"\nMatching Sessions ({len(sessions)} day(s)):")
    for s in sessions[:15]:
        print(f"  {dict(s)}")
    if len(sessions) > 15:
        print(f"  ... ({len(sessions) - 15} more)")

    # Monthly economics
    econ = [
        r for r in read_csv_rows(data_dir / "monthly_economics.csv")
        if (r.get("company_id") or "").strip() == company_id
    ]
    if econ:
        mf = pick_month_field(econ[0].keys())
        print(f"\nMonthly Economics ({len(econ)} month(s)):")
        total_contrib = Decimal("0")
        for r in sorted(econ, key=lambda x: x.get(mf) or ""):
            c_mxn = parse_decimal(r.get("contribution_mxn"))
            total_contrib += c_mxn
            sup = r.get("support_cost_mxn", "-")
            fin = r.get("financing_fee_revenue_mxn", "-")
            cof = r.get("cost_of_funds_mxn", "-")
            print(
                f"  {r.get(mf):<10} | contrib=MXN {c_mxn:>10,.2f} "
                f"| fin_rev={fin} cof={cof} support={sup}"
            )
        print(f"  LIFETIME CONTRIBUTION: MXN {total_contrib:,.2f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect full history of a single company.")
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--company-id", required=True)
    args = parser.parse_args()
    return print_company_dossier(args.data_dir, args.company_id.strip())


if __name__ == "__main__":
    raise SystemExit(main())
