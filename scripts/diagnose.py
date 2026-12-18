#!/usr/bin/env python3
"""Full diagnostic runner for the 8-CSV Clara BillPay Mexico data packet.

Run the moment the ZIP arrives:
    python3 scripts/diagnose.py --data-dir ./data
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Dict, List, Set

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from billpay_review.metrics import (
    REQUIRED_FILES,
    compute_company_review,
    validate_data_dir,
)
from billpay_review.parser import (
    parse_date,
    parse_datetime,
    parse_decimal,
    parse_year_month,
    pick_month_field,
    read_csv_rows,
)

INTERVIEWED_COMPANIES = [
    ("E01", "CMP-10749", "Finance mgr, healthcare, 51-250"),
    ("E02", "CMP-10041", "Controller, manufacturing, 251+"),
    ("E03", "CMP-10659", "Owner, healthcare, 11-50"),
    ("E04", "CMP-10888", "Admin, logistics, 11-50"),
    ("E05", "CMP-10076", "Owner, retail, 1-10"),
    ("E06", "CMP-10088", "AP lead, F&B, 251+"),
    ("E07", "CMP-10048", "Controller, education, 51-250"),
    ("E08", "CMP-10818", "Owner, healthcare, 11-50"),
    ("E09", "CMP-10062", "Office mgr, manufacturing, 11-50"),
    ("E10", "CMP-10392", "Admin, construction, 11-50"),
    ("E11", "CMP-10701", "Admin, education, 11-50"),
    ("E12", "CMP-10019", "Owner, manufacturing, 1-10"),
]


def _fmt_money(v: Decimal) -> str:
    return f"{v:,.2f}"


def _pct(num: int, den: int) -> str:
    if den == 0:
        return "n/a"
    return f"{(100.0 * num / den):.1f}%"


def run_diagnostics(data_dir: Path) -> None:
    validate_data_dir(data_dir)
    print(f"=== CLARA BILLPAY MEXICO — DIAGNOSTIC REPORT ({data_dir}) ===\n")

    # 1. Schema verification
    print("## 1. CSV Headers & Row Counts")
    tables: Dict[str, List[Dict[str, str]]] = {}
    for fname in REQUIRED_FILES:
        rows = read_csv_rows(data_dir / fname)
        tables[fname] = rows
        cols = list(rows[0].keys()) if rows else []
        print(f"- {fname}: {len(rows):,} rows | cols: {', '.join(cols)}")
    print()

    review_rows = compute_company_review(data_dir)
    review_by_id = {r["company_id"]: r for r in review_rows}
    companies = tables["companies.csv"]
    comp_by_id = {r["company_id"].strip(): r for r in companies}
    payments = tables["payments.csv"]
    allocations = tables["payment_allocations.csv"]
    economics = tables["monthly_economics.csv"]
    matching_sessions = tables["matching_sessions.csv"]

    # 2. Retention state breakdown
    print("## 2. Retention State Breakdown (Annex 1)")
    state_counts = Counter()
    state_contrib = defaultdict(lambda: Decimal("0"))
    for r in review_rows:
        st = r["retention_state"]
        state_counts[st] += 1
        state_contrib[st] += parse_decimal(r["contribution_3m_mxn"])

    total_c = len(review_rows)
    mature_c = total_c - state_counts["IMMATURE"]
    print(f"Total companies: {total_c:,} | Mature (>6m): {mature_c:,}")
    for st in ("ACTIVE", "LAPSED", "NOT_DUE", "INSUFFICIENT_DATA", "IMMATURE"):
        n = state_counts[st]
        pct_all = _pct(n, total_c)
        pct_mat = _pct(n, mature_c) if st != "IMMATURE" else "-"
        print(
            f"  {st:<18} n={n:>5} ({pct_all:>5} all | {pct_mat:>5} mature) "
            f"| Q2 contrib MXN {_fmt_money(state_contrib[st]):>14}"
        )
    print()

    # 3. FIN0_120 vs non-FIN0_120 (mature companies)
    print("## 3. FIN0_120 Entry Offer vs Non-Offer (All & Mature)")
    for label, pred in [
        ("FIN0_120", lambda c: (c.get("offer_code") or "").strip().upper() == "FIN0_120"),
        ("NO_OFFER", lambda c: (c.get("offer_code") or "").strip().upper() != "FIN0_120"),
    ]:
        cids = [c["company_id"].strip() for c in companies if pred(c)]
        st_c = Counter(review_by_id[cid]["retention_state"] for cid in cids)
        q2_sum = sum(
            (parse_decimal(review_by_id[cid]["contribution_3m_mxn"]) for cid in cids),
            Decimal("0"),
        )
        mat_n = len(cids) - st_c["IMMATURE"]
        print(
            f"  {label:<10} n={len(cids):>4} (mature={mat_n:>4}) "
            f"| ACTIVE={st_c['ACTIVE']} LAPSED={st_c['LAPSED']} NOT_DUE={st_c['NOT_DUE']} INSUFF={st_c['INSUFFICIENT_DATA']} "
            f"| Q2 contrib MXN {_fmt_money(q2_sum)}"
        )
    print()

    # 4. Segment breakdown by employee_band & erp_type
    for field in ("employee_band", "erp_type", "acquisition_channel"):
        print(f"## 4. Breakdown by {field}")
        groups: Dict[str, List[str]] = defaultdict(list)
        for c in companies:
            groups[(c.get(field) or "MISSING").strip() or "EMPTY"].append(c["company_id"].strip())
        for grp, cids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            st_c = Counter(review_by_id[cid]["retention_state"] for cid in cids)
            q2_sum = sum(
                (parse_decimal(review_by_id[cid]["contribution_3m_mxn"]) for cid in cids),
                Decimal("0"),
            )
            mat_n = len(cids) - st_c["IMMATURE"]
            lapsed_rate = _pct(st_c["LAPSED"], st_c["ACTIVE"] + st_c["LAPSED"])
            print(
                f"  {grp:<18} n={len(cids):>4} (mat={mat_n:>4}) "
                f"| ACT={st_c['ACTIVE']:>3} LAP={st_c['LAPSED']:>3} (lapsed/(act+lap)={lapsed_rate:>5}) "
                f"| Q2 MXN {_fmt_money(q2_sum):>13}"
            )
        print()

    # 5. Matching friction by origin & provider (Q2 settled payments)
    print("## 5. Q2 Settled Payments — Auto-Match Friction by Origin & Provider")
    auto_pids: Set[str] = {
        (a.get("payment_id") or "").strip()
        for a in allocations
        if (a.get("method") or "").strip().upper() == "AUTO"
    }
    by_origin_tot = Counter()
    by_origin_noauto = Counter()
    by_prov_fund_tot = Counter()
    by_prov_fund_noauto = Counter()
    prov_a_own_q2 = 0

    for p in payments:
        if (p.get("status") or "").strip().upper() != "SETTLED":
            continue
        dt = parse_datetime(p.get("created_at"))
        if dt is None or not (datetime(2026, 4, 1) <= dt < datetime(2026, 7, 1)):
            continue
        pid = (p.get("payment_id") or "").strip()
        origin = (p.get("origin") or "UNKNOWN").strip()
        prov = (p.get("provider") or "UNKNOWN").strip()
        fund = (p.get("funding") or "UNKNOWN").strip()
        not_auto = 1 if pid not in auto_pids else 0

        by_origin_tot[origin] += 1
        by_origin_noauto[origin] += not_auto
        by_prov_fund_tot[(prov, fund)] += 1
        by_prov_fund_noauto[(prov, fund)] += not_auto
        if prov == "PROV_A" and fund == "OWN_FUNDS":
            prov_a_own_q2 += 1

    for origin, tot in by_origin_tot.most_common():
        na = by_origin_noauto[origin]
        print(f"  origin={origin:<16} settled={tot:>6} | not_auto={na:>6} ({_pct(na, tot)})")
    print()
    for (prov, fund), tot in by_prov_fund_tot.most_common():
        na = by_prov_fund_noauto[(prov, fund)]
        print(f"  {prov:<8} {fund:<12} settled={tot:>6} | not_auto={na:>6} ({_pct(na, tot)})")
    print(
        f"  -> Option E sizing: PROV_A OWN_FUNDS Q2 payments = {prov_a_own_q2:,} "
        f"(annualized extra cost at +MXN 0.50 = MXN {_fmt_money(Decimal(prov_a_own_q2) * Decimal('2.00'))}/yr)"
    )
    print()

    # 6. Lifetime economics summary
    if economics:
        print("## 6. Monthly Economics Totals (All Months vs Q2 2026)")
        month_field = pick_month_field(economics[0].keys())
        q2_months = {(2026, 4), (2026, 5), (2026, 6)}
        econ_cols = [
            "payment_fee_revenue_mxn",
            "financing_fee_revenue_mxn",
            "cost_of_funds_mxn",
            "provider_cost_mxn",
            "support_cost_mxn",
            "contribution_mxn",
        ]
        avail_cols = [c for c in econ_cols if c in economics[0]]
        tot_all = defaultdict(lambda: Decimal("0"))
        tot_q2 = defaultdict(lambda: Decimal("0"))
        for row in economics:
            ym = parse_year_month(row.get(month_field))
            for col in avail_cols:
                v = parse_decimal(row.get(col))
                tot_all[col] += v
                if ym in q2_months:
                    tot_q2[col] += v
        for col in avail_cols:
            print(
                f"  {col:<28} ALL=MXN {_fmt_money(tot_all[col]):>14} | Q2=MXN {_fmt_money(tot_q2[col]):>14}"
            )
        print()

    # 7. Matching sessions summary
    if matching_sessions:
        print("## 7. Manual Matching Sessions Summary")
        tot_min = Decimal("0")
        tot_linked = 0
        cids_with_sess: Set[str] = set()
        for row in matching_sessions:
            cid = (row.get("company_id") or "").strip()
            if cid:
                cids_with_sess.add(cid)
            for k in ("minutes", "minutes_spent", "duration_minutes"):
                if k in row and row[k]:
                    tot_min += parse_decimal(row[k])
                    break
            for k in ("payments_linked", "linked_payments"):
                if k in row and row[k]:
                    tot_linked += int(float(row[k]))
                    break
        print(
            f"  Sessions={len(matching_sessions):,} | Unique companies={len(cids_with_sess):,} "
            f"| Total minutes={tot_min:,.1f} ({tot_min / Decimal(60):,.1f} hrs) | Payments linked={tot_linked:,}"
        )
        print()

    # 8. Interviewed companies E01-E12 lookup
    print("## 8. Interviewed Companies (E01–E12) Cross-Check")
    for eid, cid, note in INTERVIEWED_COMPANIES:
        if cid in review_by_id:
            r = review_by_id[cid]
            c = comp_by_id[cid]
            print(
                f"  {eid} {cid} | {r['retention_state']:<17} | bp_share={r['billpay_share_3m'] or '-':>5} "
                f"| not_auto={r['not_auto_matched_share_3m'] or '-':>5} | Q2={r['contribution_3m_mxn']:>9} "
                f"| offer={c.get('offer_code') or '-':<8} erp={c.get('erp_type') or '-'} ({note})"
            )
        else:
            print(f"  {eid} {cid} | NOT IN PACKET ({note})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full Clara BillPay case diagnostics.")
    parser.add_argument("--data-dir", type=Path, required=True, help="Folder containing the 8 CSV files.")
    args = parser.parse_args()
    run_diagnostics(args.data_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
