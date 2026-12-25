"""End-to-end Reconciliation & Retention Action Queue (Small Feature).

Turns the deterministic Annex 1 company_review output plus operational signals
from the 8-CSV packet into a prioritized, actionable queue for Product & CS.
Designed to be 100% offline, deterministic, and easy to tune or extend live.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Optional, Set

from .metrics import Q2_END_EXCLUSIVE, Q2_START_DT, compute_company_review
from .parser import parse_datetime, parse_decimal, read_csv_rows

ACTION_QUEUE_COLUMNS = [
    "priority_tier",
    "company_id",
    "retention_state",
    "employee_band",
    "erp_type",
    "contribution_3m_mxn",
    "billpay_share_3m",
    "not_auto_matched_share_3m",
    "q2_bulk_payments",
    "q2_prov_a_payments",
    "manual_matching_minutes",
    "risk_score_mxn",
    "recommended_action",
]

PRIORITY_ORDER = {
    "P1_AT_RISK_RECONCILIATION": 1,
    "P2_LAPSED_RECON_WINBACK": 2,
    "P3_SAT_SYNC_RECOVERY": 3,
    "P4_MONITOR_OR_NO_ACTION": 4,
}


@dataclass(frozen=True)
class TriageConfig:
    """Real-data calibrated thresholds (churn jumps 5.5x at >=15% unmatched; 152 ACTIVE = MXN 8.57M/yr)."""

    min_contribution_mxn: Decimal = Decimal("1500.00")
    high_unmatched_share: Decimal = Decimal("0.150")
    low_billpay_share: Decimal = Decimal("0.500")
    min_manual_minutes: Decimal = Decimal("60.0")


def _fmt_mxn(value: Decimal) -> str:
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"


def compute_action_queue(
    data_dir: Path,
    review_rows: Optional[List[Dict[str, str]]] = None,
    config: TriageConfig = TriageConfig(),
) -> List[Dict[str, str]]:
    """Build a prioritized action queue from the 8-CSV packet + company_review rows."""
    if review_rows is None:
        review_rows = compute_company_review(data_dir)

    companies = {
        (r.get("company_id") or "").strip(): r
        for r in read_csv_rows(data_dir / "companies.csv")
    }
    payments = read_csv_rows(data_dir / "payments.csv")
    sessions = read_csv_rows(data_dir / "matching_sessions.csv")
    economics = read_csv_rows(data_dir / "monthly_economics.csv")

    # Operational signals from Q2 settled payments and historical bulk/ProvA usage
    q2_bulk_count: Dict[str, int] = defaultdict(int)
    q2_prov_a_count: Dict[str, int] = defaultdict(int)
    ever_bulk_or_prov_a: Set[str] = set()

    for p in payments:
        if (p.get("status") or "").strip().upper() != "SETTLED":
            continue
        cid = (p.get("company_id") or "").strip()
        if not cid:
            continue
        origin = (p.get("origin") or "").strip().upper()
        provider = (p.get("provider") or "").strip().upper()
        if origin in ("BULK_FILE", "BULK_FILE_V2") or provider == "PROV_A":
            ever_bulk_or_prov_a.add(cid)

        dt = parse_datetime(p.get("created_at"))
        if dt is not None and Q2_START_DT <= dt < Q2_END_EXCLUSIVE:
            if origin in ("BULK_FILE", "BULK_FILE_V2"):
                q2_bulk_count[cid] += 1
            if provider == "PROV_A":
                q2_prov_a_count[cid] += 1

    # Manual matching effort (minutes) from matching_sessions.csv
    manual_minutes: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for s in sessions:
        cid = (s.get("company_id") or "").strip()
        if not cid:
            continue
        for key in ("minutes", "minutes_spent", "duration_minutes"):
            if key in s and (s.get(key) or "").strip():
                manual_minutes[cid] += parse_decimal(s.get(key))
                break

    # Historical lifetime contribution (used to prioritize lapsed & disconnected accounts)
    lifetime_contrib: Dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for e in economics:
        cid = (e.get("company_id") or "").strip()
        if cid:
            lifetime_contrib[cid] += parse_decimal(e.get("contribution_mxn"))

    queue: List[Dict[str, str]] = []
    for rev in review_rows:
        cid = rev["company_id"]
        comp = companies.get(cid, {})
        state = rev["retention_state"]
        contrib_3m = parse_decimal(rev["contribution_3m_mxn"])
        not_auto_str = rev["not_auto_matched_share_3m"]
        not_auto = parse_decimal(not_auto_str) if not_auto_str else Decimal("0")
        bp_share_str = rev["billpay_share_3m"]
        bp_share = parse_decimal(bp_share_str) if bp_share_str else None
        mins = manual_minutes[cid]
        bulk_n = q2_bulk_count[cid]
        prov_a_n = q2_prov_a_count[cid]
        lt_contrib = lifetime_contrib[cid]

        has_recon_pain = (
            not_auto >= config.high_unmatched_share
            or mins >= config.min_manual_minutes
        )

        if state == "ACTIVE" and has_recon_pain and (
            contrib_3m >= config.min_contribution_mxn
            or (bp_share is not None and bp_share < config.low_billpay_share)
        ):
            tier = "P1_AT_RISK_RECONCILIATION"
            risk_mxn = max(contrib_3m * Decimal("4"), Decimal("0"))  # Annualized Q2 run-rate
            action = (
                "Migrate to BULK_FILE_V2 (mandatory UUID) & enable next-day matcher retry "
                "before month-end close"
            )
        elif state == "LAPSED" and cid in ever_bulk_or_prov_a and lt_contrib > Decimal("0"):
            tier = "P2_LAPSED_RECON_WINBACK"
            risk_mxn = lt_contrib
            action = (
                "Targeted CS win-back after Stage 1 reconciliation fix "
                "(lead with automated UUID matching, no price discount)"
            )
        elif state == "INSUFFICIENT_DATA" and lt_contrib > Decimal("0"):
            tier = "P3_SAT_SYNC_RECOVERY"
            risk_mxn = lt_contrib
            action = (
                "Trigger SAT e.firma/CIEC or ERP reconnection workflow with finance/accountant"
            )
        else:
            tier = "P4_MONITOR_OR_NO_ACTION"
            risk_mxn = Decimal("0")
            if state == "NOT_DUE":
                action = "No churn action — seasonal/bimonthly obligation cadence (exclude from win-back)"
            elif state == "IMMATURE":
                action = "Monitor onboarding (<6 months tenure); enforce UUID bulk template early"
            elif state == "LAPSED":
                action = "Do not discount — low-margin / non-reconciliation lapse"
            else:
                action = "Healthy active account — monitor monthly auto-match rate"

        queue.append(
            {
                "priority_tier": tier,
                "company_id": cid,
                "retention_state": state,
                "employee_band": (comp.get("employee_band") or "").strip(),
                "erp_type": (comp.get("erp_type") or "").strip(),
                "contribution_3m_mxn": rev["contribution_3m_mxn"],
                "billpay_share_3m": bp_share_str,
                "not_auto_matched_share_3m": not_auto_str,
                "q2_bulk_payments": str(bulk_n),
                "q2_prov_a_payments": str(prov_a_n),
                "manual_matching_minutes": f"{mins.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP):.1f}",
                "risk_score_mxn": _fmt_mxn(risk_mxn),
                "recommended_action": action,
            }
        )

    queue.sort(
        key=lambda r: (
            PRIORITY_ORDER.get(r["priority_tier"], 99),
            -parse_decimal(r["risk_score_mxn"]),
            r["company_id"],
        )
    )
    return queue


def write_action_queue(rows: List[Dict[str, str]], output_path: Path) -> None:
    """Write prioritized action_queue.csv."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ACTION_QUEUE_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
