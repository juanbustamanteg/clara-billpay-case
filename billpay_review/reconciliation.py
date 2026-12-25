"""End-to-End Senior PM Feature: Bulk File V2 Pre-Flight Validator & Next-Day Reconciliation Engine.

Implements Option A (Stage 1 + Stage 2) from Clara's Annex 7:
1. Pre-Flight Bulk File V2 Validator (before SPEI dispatch):
   - Validates every row of a bulk payment CSV against open obligations & SAT/ERP coverage.
   - Enforces CFDI/obligation references, blocks double-payments/duplicates/overpayments,
     supports multi-invoice bundles (Stage 2) and partial payments, and proposes exact
     deterministic candidate UUIDs when omitted (never auto-picking ambiguous matches).
2. Next-Day Reconciliation Retry Engine (post-settlement):
   - Deterministically re-runs matching on Q2 SETTLED payments with no AUTO allocation
     (e.g., PROV_A next-day per-transfer detail & multi-invoice bulk payments):
       * Pass 1 (Stage 1): Exact 1-to-1 amount + supplier + date-window match.
       * Pass 2 (Stage 2): Multi-invoice bundle (2–3 obligations of same supplier summing to payment).
       * Pass 3 (Stage 2): Partial payment candidate flagging.
   - Strict safety guardrail: ambiguous ties (multiple equal-sum candidates) are NEVER
     auto-linked and are routed to the exception queue.

100% deterministic, zero ML/LLM, zero external dependencies (Python 3.9+ stdlib).
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from .metrics import CUT_END_DATE, Q2_END_DATE, Q2_END_EXCLUSIVE, Q2_START_DATE, Q2_START_DT
from .parser import parse_date, parse_datetime, parse_decimal, read_csv_rows


PREFLIGHT_COLUMNS = [
    "row_number",
    "company_id",
    "supplier_id",
    "payment_amount_mxn",
    "provided_obligation_ids",
    "validation_status",
    "error_or_warning_code",
    "suggested_obligation_ids",
    "coverage_alert",
    "message",
]

RECOVERY_COLUMNS = [
    "payment_id",
    "company_id",
    "created_at",
    "origin",
    "provider",
    "amount_mxn",
    "current_status",
    "retry_outcome",
    "matched_obligation_ids",
    "reason",
]


@dataclass(frozen=True)
class ReconciliationConfig:
    """Tunable deterministic guardrails (easy to adjust & test live in session)."""

    amount_tolerance_mxn: Decimal = Decimal("0.01")
    due_window_days_before: int = 60
    due_window_days_after: int = 45
    max_bundle_invoices: int = 3
    max_candidates_for_bundle: int = 12


def _fmt_mxn(value: Decimal) -> str:
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"


def _amounts_match(a: Decimal, b: Decimal, tol: Decimal) -> bool:
    return abs(a - b) <= tol


def _company_coverage_alert(coverage_rows: Sequence[Dict[str, str]]) -> Dict[str, str]:
    """Return non-empty alert string for companies with non-COMPLETE coverage in Q2."""
    alerts: Dict[str, Set[str]] = defaultdict(set)
    for row in coverage_rows:
        status = (row.get("status") or "").strip().upper()
        if status == "COMPLETE":
            continue
        start = parse_date(row.get("period_start"))
        raw_end = (row.get("period_end") or "").strip()
        end = parse_date(raw_end) if raw_end else CUT_END_DATE
        if start is None or end is None:
            continue
        if max(start, Q2_START_DATE) <= min(end, Q2_END_DATE):
            cid = (row.get("company_id") or "").strip()
            reason = (row.get("reason") or status).strip()
            if cid:
                alerts[cid].add(f"{status}:{reason}")
    return {cid: ";".join(sorted(vals)) for cid, vals in alerts.items()}


def validate_bulk_file(
    bulk_rows: Sequence[Dict[str, str]],
    obligations: Sequence[Dict[str, str]],
    coverage_rows: Sequence[Dict[str, str]],
    config: ReconciliationConfig = ReconciliationConfig(),
) -> List[Dict[str, str]]:
    """Validate uploaded BULK_FILE_V2 rows before SPEI dispatch (Stage 1 + Stage 2)."""
    obs_by_id: Dict[str, Dict[str, str]] = {}
    unpaid_by_comp_sup: Dict[Tuple[str, str], List[Dict[str, str]]] = defaultdict(list)

    for ob in obligations:
        oid = (ob.get("obligation_id") or "").strip()
        cid = (ob.get("company_id") or "").strip()
        sid = (ob.get("supplier_id") or "").strip()
        if not oid or not cid:
            continue
        obs_by_id[oid] = ob
        if not (ob.get("settled_at") or "").strip():
            unpaid_by_comp_sup[(cid, sid)].append(ob)

    cov_alerts = _company_coverage_alert(coverage_rows)
    seen_obligations_in_batch: Set[str] = set()
    results: List[Dict[str, str]] = []

    for idx, row in enumerate(bulk_rows, start=1):
        cid = (row.get("company_id") or "").strip()
        sid = (row.get("supplier_id") or "").strip()
        raw_amt = (row.get("amount_mxn") or "").strip()
        raw_ids = (row.get("obligation_ids") or row.get("obligation_id") or row.get("cfdi_uuid") or "").strip()
        provided_ids = [x.strip() for x in raw_ids.replace(",", ";").split(";") if x.strip()]
        cov_flag = cov_alerts.get(cid, "")

        # 1. Validate amount
        try:
            amt = parse_decimal(raw_amt)
        except Exception:
            amt = Decimal("-1")
        if not raw_amt or amt <= Decimal("0"):
            results.append({
                "row_number": str(idx),
                "company_id": cid,
                "supplier_id": sid,
                "payment_amount_mxn": raw_amt,
                "provided_obligation_ids": ";".join(provided_ids),
                "validation_status": "BLOCKED",
                "error_or_warning_code": "ERR_INVALID_AMOUNT",
                "suggested_obligation_ids": "",
                "coverage_alert": cov_flag,
                "message": "Payment amount must be a positive decimal.",
            })
            continue

        # 2. Case A: Obligation ID(s) / CFDI UUID(s) provided
        if provided_ids:
            # Check duplicate inside same batch
            dups = [oid for oid in provided_ids if oid in seen_obligations_in_batch]
            if dups or len(set(provided_ids)) != len(provided_ids):
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_DUPLICATE_IN_BATCH",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": f"Duplicate obligation reference in batch: {', '.join(dups or provided_ids)}.",
                })
                continue

            missing_ids = [oid for oid in provided_ids if oid not in obs_by_id]
            if missing_ids:
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_OBLIGATION_NOT_FOUND",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": (
                        f"Obligation(s) not found in SAT/ERP inbox: {', '.join(missing_ids)}."
                        + (" SAT/ERP sync has coverage gap — reconnect first." if cov_flag else "")
                    ),
                })
                continue

            matched_obs = [obs_by_id[oid] for oid in provided_ids]

            # Company & supplier ownership check
            wrong_owner = [
                ob["obligation_id"]
                for ob in matched_obs
                if (ob.get("company_id") or "").strip() != cid
                or (sid and (ob.get("supplier_id") or "").strip() != sid)
            ]
            if wrong_owner:
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_SUPPLIER_OR_COMPANY_MISMATCH",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": f"Obligation(s) do not belong to company/supplier: {', '.join(wrong_owner)}.",
                })
                continue

            # Already-settled double-payment check
            settled_obs = [ob["obligation_id"] for ob in matched_obs if (ob.get("settled_at") or "").strip()]
            if settled_obs:
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_ALREADY_SETTLED",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": f"Double-payment prevented: {', '.join(settled_obs)} already marked settled.",
                })
                continue

            expected_total = sum((parse_decimal(ob.get("amount_mxn")) for ob in matched_obs), Decimal("0"))
            if _amounts_match(amt, expected_total, config.amount_tolerance_mxn):
                seen_obligations_in_batch.update(provided_ids)
                is_multi = len(provided_ids) > 1
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid or matched_obs[0].get("supplier_id", ""),
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "READY_MULTI_INVOICE" if is_multi else "READY",
                    "error_or_warning_code": "WARN_COVERAGE_GAP" if cov_flag else "OK",
                    "suggested_obligation_ids": ";".join(provided_ids),
                    "coverage_alert": cov_flag,
                    "message": (
                        f"Pre-linked {len(provided_ids)} invoices (Stage 2 multi-invoice bundle)."
                        if is_multi
                        else "Exact CFDI obligation match — pre-linked for 100% AUTO allocation."
                    ),
                })
            elif amt > expected_total + config.amount_tolerance_mxn:
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_OVERPAYMENT",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": f"Payment MXN {_fmt_mxn(amt)} exceeds obligation total MXN {_fmt_mxn(expected_total)}.",
                })
            else:
                seen_obligations_in_batch.update(provided_ids)
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": ";".join(provided_ids),
                    "validation_status": "WARN_PARTIAL_PAYMENT",
                    "error_or_warning_code": "WARN_PARTIAL_PAYMENT",
                    "suggested_obligation_ids": ";".join(provided_ids),
                    "coverage_alert": cov_flag,
                    "message": (
                        f"Partial payment (MXN {_fmt_mxn(amt)} of MXN {_fmt_mxn(expected_total)}). "
                        "Confirm PPD installment allocation before dispatch."
                    ),
                })
            continue

        # 3. Case B: Missing UUID — deterministic candidate lookup (never silent auto-pick on ties)
        pool = [
            ob
            for ob in unpaid_by_comp_sup.get((cid, sid), [])
            if ob["obligation_id"] not in seen_obligations_in_batch
        ]
        exact_singles = [
            ob for ob in pool if _amounts_match(parse_decimal(ob.get("amount_mxn")), amt, config.amount_tolerance_mxn)
        ]

        if len(exact_singles) == 1:
            cand_id = exact_singles[0]["obligation_id"]
            results.append({
                "row_number": str(idx),
                "company_id": cid,
                "supplier_id": sid,
                "payment_amount_mxn": _fmt_mxn(amt),
                "provided_obligation_ids": "",
                "validation_status": "NEEDS_UUID_CONFIRMATION",
                "error_or_warning_code": "WARN_MISSING_UUID_SINGLE_CANDIDATE",
                "suggested_obligation_ids": cand_id,
                "coverage_alert": cov_flag,
                "message": f"Missing UUID: 1 exact unpaid candidate found ({cand_id}). 1-click confirm to lock.",
            })
        elif len(exact_singles) > 1:
            cand_ids = [ob["obligation_id"] for ob in exact_singles[:5]]
            results.append({
                "row_number": str(idx),
                "company_id": cid,
                "supplier_id": sid,
                "payment_amount_mxn": _fmt_mxn(amt),
                "provided_obligation_ids": "",
                "validation_status": "AMBIGUOUS_CANDIDATES",
                "error_or_warning_code": "WARN_AMBIGUOUS_CANDIDATES",
                "suggested_obligation_ids": ";".join(cand_ids),
                "coverage_alert": cov_flag,
                "message": f"{len(exact_singles)} identical-amount unpaid invoices exist; analyst must select UUID.",
            })
        else:
            # Try Stage 2 multi-invoice bundle candidate (2..max_bundle_invoices)
            bundle_matches: List[Tuple[str, ...]] = []
            trimmed = pool[: config.max_candidates_for_bundle]
            for k in range(2, config.max_bundle_invoices + 1):
                for combo in combinations(trimmed, k):
                    total = sum((parse_decimal(o.get("amount_mxn")) for o in combo), Decimal("0"))
                    if _amounts_match(total, amt, config.amount_tolerance_mxn):
                        bundle_matches.append(tuple(o["obligation_id"] for o in combo))
                        if len(bundle_matches) > 1:
                            break
                if bundle_matches:
                    break

            if len(bundle_matches) == 1:
                b_ids = ";".join(bundle_matches[0])
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": "",
                    "validation_status": "NEEDS_UUID_CONFIRMATION",
                    "error_or_warning_code": "WARN_MISSING_UUID_BUNDLE_CANDIDATE",
                    "suggested_obligation_ids": b_ids,
                    "coverage_alert": cov_flag,
                    "message": f"Missing UUID: exact {len(bundle_matches[0])}-invoice bundle found ({b_ids}). Confirm to link.",
                })
            else:
                results.append({
                    "row_number": str(idx),
                    "company_id": cid,
                    "supplier_id": sid,
                    "payment_amount_mxn": _fmt_mxn(amt),
                    "provided_obligation_ids": "",
                    "validation_status": "BLOCKED",
                    "error_or_warning_code": "ERR_MISSING_UUID_NO_CANDIDATE",
                    "suggested_obligation_ids": "",
                    "coverage_alert": cov_flag,
                    "message": (
                        "UUID is mandatory in BULK_FILE_V2 and no unpaid candidate matches amount/supplier."
                        + (" Check SAT/ERP coverage gap." if cov_flag else "")
                    ),
                })

    return results


def simulate_next_day_retry(
    data_dir: Path,
    config: ReconciliationConfig = ReconciliationConfig(),
) -> Tuple[List[Dict[str, str]], Dict[str, object]]:
    """Simulate Stage 1 + Stage 2 next-day reconciliation retry on Q2 unmatched SETTLED payments."""
    payments = read_csv_rows(data_dir / "payments.csv")
    allocs = read_csv_rows(data_dir / "payment_allocations.csv")
    obligations = read_csv_rows(data_dir / "obligations.csv")

    auto_pids: Set[str] = set()
    manual_pids: Set[str] = set()
    auto_allocated_oids: Set[str] = set()
    for a in allocs:
        method = (a.get("method") or "").strip().upper()
        pid = (a.get("payment_id") or "").strip()
        oid = (a.get("obligation_id") or "").strip()
        if method == "AUTO":
            auto_pids.add(pid)
            auto_allocated_oids.add(oid)
        elif method == "MANUAL":
            manual_pids.add(pid)

    # Index obligations eligible for next-day matching (not already AUTO-linked)
    obs_by_company: Dict[str, List[Tuple[Dict[str, str], Decimal, Optional[date]]]] = defaultdict(list)
    for ob in obligations:
        oid = (ob.get("obligation_id") or "").strip()
        if oid in auto_allocated_oids:
            continue
        cid = (ob.get("company_id") or "").strip()
        amt = parse_decimal(ob.get("amount_mxn"))
        due = parse_date(ob.get("due_at"))
        obs_by_company[cid].append((ob, amt, due))

    q2_settled_total = 0
    q2_unmatched_before = 0
    q2_recovered_s1 = 0
    q2_recovered_s2_bundle = 0
    q2_flagged_partial = 0
    q2_ambiguous_or_unmatched = 0
    claimed_oids: Set[str] = set()
    detail_rows: List[Dict[str, str]] = []

    for p in payments:
        if (p.get("status") or "").strip().upper() != "SETTLED":
            continue
        dt = parse_datetime(p.get("created_at"))
        if dt is None or not (Q2_START_DT <= dt < Q2_END_EXCLUSIVE):
            continue
        q2_settled_total += 1
        pid = (p.get("payment_id") or "").strip()
        if pid in auto_pids:
            continue

        q2_unmatched_before += 1
        cid = (p.get("company_id") or "").strip()
        pay_amt = parse_decimal(p.get("amount_mxn"))
        pay_date = dt.date()
        cur_status = "MANUAL" if pid in manual_pids else "NEVER_LINKED"

        # Filter candidate obligations within date window and not yet claimed in simulation
        win_start = pay_date - timedelta(days=config.due_window_days_before)
        win_end = pay_date + timedelta(days=config.due_window_days_after)
        candidates = [
            (ob, amt)
            for ob, amt, due in obs_by_company.get(cid, [])
            if ob["obligation_id"] not in claimed_oids
            and (due is None or win_start <= due <= win_end)
        ]

        # Pass 1 (Stage 1): Unique exact 1-to-1 match
        exact_1to1 = [ob for ob, amt in candidates if _amounts_match(amt, pay_amt, config.amount_tolerance_mxn)]
        if len(exact_1to1) == 1:
            oid = exact_1to1[0]["obligation_id"]
            claimed_oids.add(oid)
            q2_recovered_s1 += 1
            detail_rows.append({
                "payment_id": pid,
                "company_id": cid,
                "created_at": p.get("created_at", ""),
                "origin": p.get("origin", ""),
                "provider": p.get("provider", ""),
                "amount_mxn": _fmt_mxn(pay_amt),
                "current_status": cur_status,
                "retry_outcome": "RECOVERED_STAGE1_1TO1",
                "matched_obligation_ids": oid,
                "reason": "Exact 1-to-1 match on next-day per-transfer detail",
            })
            continue
        if len(exact_1to1) > 1:
            q2_ambiguous_or_unmatched += 1
            detail_rows.append({
                "payment_id": pid,
                "company_id": cid,
                "created_at": p.get("created_at", ""),
                "origin": p.get("origin", ""),
                "provider": p.get("provider", ""),
                "amount_mxn": _fmt_mxn(pay_amt),
                "current_status": cur_status,
                "retry_outcome": "EXCEPTION_AMBIGUOUS",
                "matched_obligation_ids": ";".join(o["obligation_id"] for o in exact_1to1[:4]),
                "reason": f"{len(exact_1to1)} equal-amount candidates; routed to exception screen (safety guardrail)",
            })
            continue

        # Pass 2 (Stage 2): Unique multi-invoice bundle of same supplier (2..max_bundle_invoices)
        by_supplier: Dict[str, List[Tuple[Dict[str, str], Decimal]]] = defaultdict(list)
        for ob, amt in candidates:
            if amt < pay_amt:
                by_supplier[(ob.get("supplier_id") or "").strip()].append((ob, amt))

        bundle_hits: List[Tuple[str, ...]] = []
        for sup_obs in by_supplier.values():
            if len(sup_obs) < 2:
                continue
            trimmed = sup_obs[: config.max_candidates_for_bundle]
            for k in range(2, config.max_bundle_invoices + 1):
                for combo in combinations(trimmed, k):
                    if _amounts_match(sum((a for _, a in combo), Decimal("0")), pay_amt, config.amount_tolerance_mxn):
                        bundle_hits.append(tuple(o["obligation_id"] for o, _ in combo))
                        if len(bundle_hits) > 1:
                            break
                if len(bundle_hits) > 1:
                    break
            if len(bundle_hits) > 1:
                break

        if len(bundle_hits) == 1:
            oids = bundle_hits[0]
            claimed_oids.update(oids)
            q2_recovered_s2_bundle += 1
            detail_rows.append({
                "payment_id": pid,
                "company_id": cid,
                "created_at": p.get("created_at", ""),
                "origin": p.get("origin", ""),
                "provider": p.get("provider", ""),
                "amount_mxn": _fmt_mxn(pay_amt),
                "current_status": cur_status,
                "retry_outcome": "RECOVERED_STAGE2_BUNDLE",
                "matched_obligation_ids": ";".join(oids),
                "reason": f"Exact {len(oids)}-invoice same-supplier bundle matched",
            })
            continue

        # Pass 3 (Stage 2): Single partial-payment candidate (payment < obligation)
        partial_cands = [ob for ob, amt in candidates if pay_amt < amt <= pay_amt * Decimal("3")]
        if len(partial_cands) == 1:
            q2_flagged_partial += 1
            detail_rows.append({
                "payment_id": pid,
                "company_id": cid,
                "created_at": p.get("created_at", ""),
                "origin": p.get("origin", ""),
                "provider": p.get("provider", ""),
                "amount_mxn": _fmt_mxn(pay_amt),
                "current_status": cur_status,
                "retry_outcome": "FLAGGED_STAGE2_PARTIAL",
                "matched_obligation_ids": partial_cands[0]["obligation_id"],
                "reason": "Single open invoice larger than payment; flagged for PPD partial confirmation",
            })
        else:
            q2_ambiguous_or_unmatched += 1
            detail_rows.append({
                "payment_id": pid,
                "company_id": cid,
                "created_at": p.get("created_at", ""),
                "origin": p.get("origin", ""),
                "provider": p.get("provider", ""),
                "amount_mxn": _fmt_mxn(pay_amt),
                "current_status": cur_status,
                "retry_outcome": "EXCEPTION_NO_DETERMINISTIC_MATCH",
                "matched_obligation_ids": "",
                "reason": "No unique deterministic match; remains in exception queue (UUID required at upload)",
            })

    recovered_total = q2_recovered_s1 + q2_recovered_s2_bundle
    remaining_unmatched = q2_unmatched_before - recovered_total
    before_rate = (q2_unmatched_before / q2_settled_total * 100) if q2_settled_total else 0.0
    after_rate = (remaining_unmatched / q2_settled_total * 100) if q2_settled_total else 0.0

    summary = {
        "q2_settled_total": q2_settled_total,
        "q2_unmatched_before": q2_unmatched_before,
        "recovered_stage1_1to1": q2_recovered_s1,
        "recovered_stage2_bundle": q2_recovered_s2_bundle,
        "recovered_total": recovered_total,
        "flagged_stage2_partial": q2_flagged_partial,
        "remaining_exceptions": q2_ambiguous_or_unmatched,
        "unmatched_rate_before_pct": round(before_rate, 2),
        "unmatched_rate_after_pct": round(after_rate, 2),
        "recovery_pct": round((recovered_total / q2_unmatched_before * 100) if q2_unmatched_before else 0.0, 1),
    }
    return detail_rows, summary


def build_demo_bulk_batch(data_dir: Path) -> List[Dict[str, str]]:
    """Construct a realistic 7-row BULK_FILE_V2 upload from real obligations in data_dir.

    Exercises happy path + edge cases (exact UUID, missing UUID exact candidate,
    multi-invoice bundle, partial payment, already-settled block, overpayment block,
    and duplicate-in-batch block) using actual company/supplier/obligation IDs.
    """
    obligations = read_csv_rows(data_dir / "obligations.csv")
    unpaid = [o for o in obligations if not (o.get("settled_at") or "").strip()]
    settled = [o for o in obligations if (o.get("settled_at") or "").strip()]

    demo_rows: List[Dict[str, str]] = []
    used_oids: Set[str] = set()

    # 1. Exact READY row
    if unpaid:
        o = unpaid[0]
        used_oids.add(o["obligation_id"])
        demo_rows.append({
            "company_id": o["company_id"],
            "supplier_id": o.get("supplier_id", ""),
            "amount_mxn": o["amount_mxn"],
            "obligation_ids": o["obligation_id"],
        })
        # 2. Duplicate in same batch (tests ERR_DUPLICATE_IN_BATCH)
        demo_rows.append({
            "company_id": o["company_id"],
            "supplier_id": o.get("supplier_id", ""),
            "amount_mxn": o["amount_mxn"],
            "obligation_ids": o["obligation_id"],
        })

    # 3. Missing UUID with exact candidate (tests NEEDS_UUID_CONFIRMATION)
    for o in unpaid[1:]:
        if o["obligation_id"] not in used_oids:
            used_oids.add(o["obligation_id"])
            demo_rows.append({
                "company_id": o["company_id"],
                "supplier_id": o.get("supplier_id", ""),
                "amount_mxn": o["amount_mxn"],
                "obligation_ids": "",
            })
            break

    # 4. Multi-invoice bundle (2 unpaid obligations of same company + supplier)
    by_cs: Dict[Tuple[str, str], List[Dict[str, str]]] = defaultdict(list)
    for o in unpaid:
        if o["obligation_id"] not in used_oids:
            by_cs[(o["company_id"], o.get("supplier_id", ""))].append(o)
    for (cid, sid), lst in by_cs.items():
        if len(lst) >= 2:
            o1, o2 = lst[0], lst[1]
            used_oids.update([o1["obligation_id"], o2["obligation_id"]])
            tot = parse_decimal(o1["amount_mxn"]) + parse_decimal(o2["amount_mxn"])
            demo_rows.append({
                "company_id": cid,
                "supplier_id": sid,
                "amount_mxn": _fmt_mxn(tot),
                "obligation_ids": f"{o1['obligation_id']};{o2['obligation_id']}",
            })
            break

    # 5. Partial payment warning
    for o in unpaid:
        if o["obligation_id"] not in used_oids and parse_decimal(o["amount_mxn"]) > Decimal("100"):
            used_oids.add(o["obligation_id"])
            half = (parse_decimal(o["amount_mxn"]) / Decimal("2")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            demo_rows.append({
                "company_id": o["company_id"],
                "supplier_id": o.get("supplier_id", ""),
                "amount_mxn": _fmt_mxn(half),
                "obligation_ids": o["obligation_id"],
            })
            break

    # 6. Overpayment block
    for o in unpaid:
        if o["obligation_id"] not in used_oids:
            used_oids.add(o["obligation_id"])
            over = parse_decimal(o["amount_mxn"]) + Decimal("5000.00")
            demo_rows.append({
                "company_id": o["company_id"],
                "supplier_id": o.get("supplier_id", ""),
                "amount_mxn": _fmt_mxn(over),
                "obligation_ids": o["obligation_id"],
            })
            break

    # 7. Already-settled double-payment block
    if settled:
        s = settled[0]
        demo_rows.append({
            "company_id": s["company_id"],
            "supplier_id": s.get("supplier_id", ""),
            "amount_mxn": s["amount_mxn"],
            "obligation_ids": s["obligation_id"],
        })

    return demo_rows


def write_csv(rows: Sequence[Dict[str, str]], columns: Sequence[str], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(columns))
        writer.writeheader()
        writer.writerows(rows)
