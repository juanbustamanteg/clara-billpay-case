#!/usr/bin/env python3
"""Generate a high-fidelity SYNTHETIC 8-CSV mock packet matching Annexes 1–6.

Includes:
- All 12 exact interviewed companies (E01–E12: CMP-10749 .. CMP-10019) with
  histories faithful to their Annex 3 interviews.
- Exact Annex 4 unit economics (MXN 9.00 SPEI, 2.0% financing fee, 0.5% CoF,
  MXN 3.00 Prov A / MXN 3.50 Prov B, MXN 120 support contact).
- Populated `dashboard_snapshot.csv` using exact Annex 1 30-day tenure periods.

Strictly for local testing/rehearsal in gitignored `mock_data/` until Clara's
real 8 CSVs arrive in `data/`.

Usage:
    python3 scripts/generate_synthetic_data.py --out mock_data --companies 200 --seed 42
"""

from __future__ import annotations

import argparse
import csv
import random
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Set, Tuple

CUT_DATE = date(2026, 7, 5)

# Exact Annex 3 interviewed companies (Id, company_id, archetype, industry, band, erp, channel, offer)
INTERVIEW_SPECS = [
    ("E01", "CMP-10749", "LAPSED_BANK", "healthcare", "51-250", "SPREADSHEET", "SALES", ""),
    ("E02", "CMP-10041", "LAPSED_RECON", "manufacturing", "251+", "DESKTOP_ERP", "SALES", ""),
    ("E03", "CMP-10659", "LAPSED_PROMO", "healthcare", "11-50", "NONE", "SALES", "FIN0_120"),
    ("E04", "CMP-10888", "LAPSED_LOWVOL", "logistics", "11-50", "NONE", "SELF_SERVE", ""),
    ("E05", "CMP-10076", "LAPSED_LOWVOL", "retail", "1-10", "NONE", "ACCOUNTANT", ""),
    ("E06", "CMP-10088", "ACTIVE_AT_RISK", "food_beverage", "251+", "DESKTOP_ERP", "SALES", ""),
    ("E07", "CMP-10048", "ACTIVE_V2_CLEAN", "education", "51-250", "CLOUD_ERP", "SALES", ""),
    ("E08", "CMP-10818", "ACTIVE_HEALTHY", "healthcare", "11-50", "SPREADSHEET", "SELF_SERVE", ""),
    ("E09", "CMP-10062", "NOT_DUE_BIMONTHLY", "manufacturing", "11-50", "NONE", "ACCOUNTANT", ""),
    ("E10", "CMP-10392", "NOT_DUE_PROJECT", "construction", "11-50", "SPREADSHEET", "SALES", ""),
    ("E11", "CMP-10701", "NOT_DUE_SEASONAL", "education", "11-50", "SPREADSHEET", "SELF_SERVE", ""),
    ("E12", "CMP-10019", "INSUFF_SAT", "manufacturing", "1-10", "NONE", "ACCOUNTANT", ""),
]


def _q2(val: Decimal) -> str:
    return f"{val.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"


def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _iter_months(start_ym: Tuple[int, int], end_ym: Tuple[int, int]) -> List[Tuple[int, int]]:
    y, m = start_ym
    out: List[Tuple[int, int]] = []
    while (y, m) <= end_ym:
        out.append((y, m))
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def generate_synthetic_packet(out_dir: Path, n_companies: int = 200, seed: int = 42) -> None:
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)

    companies: List[Dict[str, str]] = []
    obligations: List[Dict[str, str]] = []
    payments: List[Dict[str, str]] = []
    allocations: List[Dict[str, str]] = []
    sessions: List[Dict[str, str]] = []
    coverage: List[Dict[str, str]] = []
    economics: List[Dict[str, str]] = []

    ob_seq = 1
    pay_seq = 1

    # Track settled payment dates per company for dashboard_snapshot.csv
    settled_dates_by_cid: Dict[str, List[date]] = defaultdict(list)
    act_date_by_cid: Dict[str, date] = {}

    fleet_archetypes = [
        "ACTIVE_AT_RISK",
        "ACTIVE_V2_CLEAN",
        "ACTIVE_HEALTHY",
        "LAPSED_RECON",
        "LAPSED_PROMO",
        "LAPSED_LOWVOL",
        "NOT_DUE_BIMONTHLY",
        "INSUFF_SAT",
        "IMMATURE",
    ]
    fleet_weights = [15, 8, 22, 10, 14, 7, 10, 6, 8]

    total_specs = []
    for _, cid, arch, ind, band, erp, ch, offer in INTERVIEW_SPECS:
        total_specs.append((cid, arch, ind, band, erp, ch, offer))

    remaining = max(0, n_companies - len(total_specs))
    for i in range(1, remaining + 1):
        cid = f"CMP-{20000 + i}"
        arch = rng.choices(fleet_archetypes, weights=fleet_weights, k=1)[0]
        ind = rng.choice(["manufacturing", "healthcare", "retail", "food_beverage", "logistics", "education"])
        if arch in ("ACTIVE_AT_RISK", "ACTIVE_V2_CLEAN", "LAPSED_RECON"):
            band = rng.choice(["51-250", "251+"])
            erp = rng.choice(["DESKTOP_ERP", "CLOUD_ERP"])
            ch = "SALES"
            offer = ""
        elif arch == "LAPSED_PROMO":
            band = rng.choice(["1-10", "11-50"])
            erp = rng.choice(["NONE", "SPREADSHEET"])
            ch = rng.choice(["SALES", "SELF_SERVE"])
            offer = "FIN0_120"
        else:
            band = rng.choice(["1-10", "11-50", "51-250"])
            erp = rng.choice(["NONE", "SPREADSHEET", "CLOUD_ERP"])
            ch = rng.choice(["SALES", "SELF_SERVE", "ACCOUNTANT"])
            offer = ""
        total_specs.append((cid, arch, ind, band, erp, ch, offer))

    for cid, arch, ind, band, erp, ch, offer in total_specs:
        if arch == "IMMATURE":
            act_date = date(2026, rng.randint(1, 6), rng.randint(10, 28))
        elif arch == "LAPSED_PROMO":
            act_date = date(2025, rng.randint(9, 12), rng.randint(1, 25))
        else:
            act_date = date(2025, rng.randint(2, 11), rng.randint(1, 25))

        act_date_by_cid[cid] = act_date
        offer_end_date = (act_date + timedelta(days=120)) if offer == "FIN0_120" else None
        has_own = "Y" if arch in ("ACTIVE_AT_RISK", "ACTIVE_V2_CLEAN", "LAPSED_RECON", "ACTIVE_HEALTHY", "LAPSED_BANK") else "N"
        consent = "Y" if (cid in ("CMP-10088", "CMP-10041", "CMP-10048") or rng.random() < 0.75) else "N"

        companies.append(
            {
                "company_id": cid,
                "activated_at": f"{act_date.isoformat()} 10:00:00",
                "acquisition_channel": ch,
                "offer_code": offer,
                "offer_ends_at": offer_end_date.isoformat() if offer_end_date else "",
                "industry": ind,
                "state": rng.choice(["CDMX", "NL", "JAL", "EDOMEX", "QRO"]),
                "employee_band": band,
                "finance_team_size": str(rng.randint(3, 9) if band in ("51-250", "251+") else rng.randint(1, 2)),
                "erp_type": erp,
                "has_own_funds_account": has_own,
                "credit_line_mxn": str(rng.choice([500000, 1200000, 2500000]) if band in ("51-250", "251+") else rng.choice([100000, 250000])),
                "analytics_consent": consent,
            }
        )

        # Data coverage
        if arch == "INSUFF_SAT":
            coverage.append({"company_id": cid, "period_start": act_date.isoformat(), "period_end": "2026-04-12", "status": "COMPLETE", "reason": ""})
            coverage.append({"company_id": cid, "period_start": "2026-04-13", "period_end": CUT_DATE.isoformat(), "status": "DISCONNECTED", "reason": "SAT_EXPIRED"})
        else:
            coverage.append({"company_id": cid, "period_start": act_date.isoformat(), "period_end": CUT_DATE.isoformat(), "status": "COMPLETE", "reason": ""})

        # Monthly buckets for exact Annex 4 economics
        pay_fee_m: Dict[Tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0"))
        fin_fee_m: Dict[Tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0"))
        cof_m: Dict[Tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0"))
        prov_cost_m: Dict[Tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0"))
        sup_cost_m: Dict[Tuple[int, int], Decimal] = defaultdict(lambda: Decimal("0"))

        active_months = _iter_months((act_date.year, act_date.month), (2026, 6))
        for y, m in active_months:
            # Decide obligations & payment activity for month (y, m)
            is_q2 = (y == 2026 and m in (4, 5, 6))

            if arch == "NOT_DUE_BIMONTHLY":
                if m % 2 == 0:
                    continue  # Bimonthly odd months only (RCV/INFONAVIT on 17th)
                n_ob = 1
            elif arch in ("NOT_DUE_PROJECT", "NOT_DUE_SEASONAL"):
                if is_q2:
                    continue
                n_ob = rng.randint(2, 4)
            elif band in ("51-250", "251+"):
                n_ob = rng.randint(6, 12)
            else:
                n_ob = rng.randint(2, 5)

            # Determine whether company pays via BillPay in this month
            month_start = date(y, m, 1)
            pays_billpay_this_month = False
            if arch in ("ACTIVE_AT_RISK", "ACTIVE_V2_CLEAN", "ACTIVE_HEALTHY", "IMMATURE"):
                pays_billpay_this_month = True
            elif arch == "LAPSED_PROMO":
                pays_billpay_this_month = offer_end_date is not None and month_start <= offer_end_date
            elif arch in ("LAPSED_RECON", "LAPSED_BANK", "LAPSED_LOWVOL"):
                pays_billpay_this_month = (y, m) <= (2026, 3)
            elif arch == "INSUFF_SAT":
                pays_billpay_this_month = (y, m) <= (2026, 2)
            elif arch == "NOT_DUE_BIMONTHLY":
                pays_billpay_this_month = (y, m) <= (2026, 3)

            # Ensure activation month always has >=1 settled payment
            if (y, m) == (act_date.year, act_date.month):
                pays_billpay_this_month = True

            unmatched_in_month = 0
            for k in range(n_ob):
                ob_id = f"OB-{ob_seq:06d}"
                ob_seq += 1
                due_day = 17 if arch == "NOT_DUE_BIMONTHLY" else min(28, max(act_date.day if (y, m) == (act_date.year, act_date.month) else 3, rng.randint(5, 26)))
                due_d = date(y, m, due_day)
                amt = Decimal(str(round(rng.uniform(25000, 140000) if band in ("51-250", "251+") else rng.uniform(4000, 28000), 2)))

                if pays_billpay_this_month:
                    bp_prob = 0.55 if (arch == "ACTIVE_AT_RISK" and is_q2) else 0.85
                    use_bp = (k == 0) or (rng.random() < bp_prob)
                else:
                    use_bp = False

                channel = "BILLPAY" if use_bp else "OUTSIDE"
                # Only record obligations while coverage is COMPLETE
                if not (arch == "INSUFF_SAT" and due_d > date(2026, 4, 12)):
                    obligations.append(
                        {
                            "obligation_id": ob_id,
                            "company_id": cid,
                            "obligation_type": "GOV_RCV_INFONAVIT" if arch == "NOT_DUE_BIMONTHLY" else "SUPPLIER_INVOICE",
                            "supplier_id": f"SUP-{rng.randint(100, 999)}",
                            "source": "SCHEDULE" if arch == "NOT_DUE_BIMONTHLY" else ("ERP_SYNC" if erp == "CLOUD_ERP" else "SAT_SYNC"),
                            "issued_at": (due_d - timedelta(days=14)).isoformat(),
                            "due_at": due_d.isoformat(),
                            "due_source": "SCHEDULE" if arch == "NOT_DUE_BIMONTHLY" else "TERMS_DEFAULT",
                            "amount_mxn": _q2(amt),
                            "settled_at": due_d.isoformat(),
                            "settled_channel": channel,
                            "channel_source": "CLARA_PAYMENT" if use_bp else "SUPPLIER_RECEIPT",
                        }
                    )

                if use_bp:
                    pid = f"PAY-{pay_seq:06d}"
                    pay_seq += 1
                    if arch == "ACTIVE_V2_CLEAN" and (y, m) == (2026, 6):
                        origin = "BULK_FILE_V2"
                    elif arch in ("ACTIVE_AT_RISK", "LAPSED_RECON", "ACTIVE_V2_CLEAN"):
                        origin = "BULK_FILE"
                    elif arch == "NOT_DUE_BIMONTHLY":
                        origin = "SCHEDULED"
                    else:
                        origin = rng.choice(["INVOICES_MODULE", "SINGLE"])

                    use_credit = (has_own == "N") or (arch == "LAPSED_PROMO") or (rng.random() < 0.45)
                    funding = "CREDIT_LINE" if use_credit else "OWN_FUNDS"
                    prov = "PROV_B" if funding == "CREDIT_LINE" else "PROV_A"
                    # Mid-market own-funds bulk goes through PROV_A (core case friction)
                    if arch in ("ACTIVE_AT_RISK", "LAPSED_RECON") and rng.random() < 0.70:
                        funding, prov = "OWN_FUNDS", "PROV_A"

                    in_promo = offer_end_date is not None and due_d <= offer_end_date
                    fin_fee = Decimal("0") if (not use_credit or in_promo) else (amt * Decimal("0.02"))
                    cof = (amt * Decimal("0.005")) if use_credit else Decimal("0")
                    pcost = Decimal("3.00") if prov == "PROV_A" else Decimal("3.50")

                    pay_fee_m[(y, m)] += Decimal("9.00")
                    fin_fee_m[(y, m)] += fin_fee
                    cof_m[(y, m)] += cof
                    prov_cost_m[(y, m)] += pcost

                    payments.append(
                        {
                            "payment_id": pid,
                            "company_id": cid,
                            "created_at": f"{due_d.isoformat()} 11:15:00",
                            "origin": origin,
                            "batch_id": f"B-{cid}-{y}{m:02d}" if "BULK" in origin else "",
                            "funding": funding,
                            "provider": prov,
                            "amount_mxn": _q2(amt),
                            "status": "SETTLED",
                            "fee_mxn": _q2(Decimal("9.00") + fin_fee),
                        }
                    )
                    settled_dates_by_cid[cid].append(due_d)

                    # Auto-match logic: BULK_FILE + PROV_A fails heavily; BULK_FILE_V2 fixes it!
                    if origin == "BULK_FILE" and prov == "PROV_A":
                        auto_prob = 0.18
                    elif origin == "BULK_FILE_V2":
                        auto_prob = 0.96
                    else:
                        auto_prob = 0.93

                    if rng.random() < auto_prob:
                        allocations.append(
                            {
                                "payment_id": pid,
                                "obligation_id": ob_id,
                                "method": "AUTO",
                                "allocated_at": f"{due_d.isoformat()} 11:20:00",
                            }
                        )
                    else:
                        unmatched_in_month += 1
                        if rng.random() < 0.65:
                            allocations.append(
                                {
                                    "payment_id": pid,
                                    "obligation_id": ob_id,
                                    "method": "MANUAL",
                                    "allocated_at": f"{(due_d + timedelta(days=2)).isoformat()} 17:00:00",
                                }
                            )

            # Support contacts & manual matching sessions on month-end close
            if unmatched_in_month >= 2:
                sup_cost_m[(y, m)] += Decimal("120.00") * Decimal(rng.randint(1, 2))
                if consent == "Y" and date(y, m, 28) >= date(2026, 1, 15):
                    sessions.append(
                        {
                            "company_id": cid,
                            "session_date": f"{y:04d}-{m:02d}-28",
                            "minutes": str(unmatched_in_month * rng.randint(8, 15)),
                            "payments_linked": str(unmatched_in_month),
                        }
                    )

            # Emit monthly_economics row using exact Annex 4 formula
            contrib = pay_fee_m[(y, m)] + fin_fee_m[(y, m)] - cof_m[(y, m)] - prov_cost_m[(y, m)] - sup_cost_m[(y, m)]
            economics.append(
                {
                    "company_id": cid,
                    "month": f"{y:04d}-{m:02d}",
                    "payment_fee_revenue_mxn": _q2(pay_fee_m[(y, m)]),
                    "financing_fee_revenue_mxn": _q2(fin_fee_m[(y, m)]),
                    "cost_of_funds_mxn": _q2(cof_m[(y, m)]),
                    "provider_cost_mxn": _q2(prov_cost_m[(y, m)]),
                    "support_cost_mxn": _q2(sup_cost_m[(y, m)]),
                    "contribution_mxn": _q2(contrib),
                }
            )

    # Build dashboard_snapshot.csv per Annex 1 (30-day tenure_period, only completed periods)
    cohorts: Dict[str, List[str]] = defaultdict(list)
    for cid, ad in act_date_by_cid.items():
        cohorts[f"{ad.year:04d}-{ad.month:02d}"].append(cid)

    dashboard_rows: List[Dict[str, str]] = []
    for cohort_month in sorted(cohorts):
        cids = cohorts[cohort_month]
        cohort_size = len(cids)
        max_act = max(act_date_by_cid[c] for c in cids)
        max_complete_periods = ((CUT_DATE - max_act).days + 1) // 30
        for period in range(1, max_complete_periods + 1):
            d_lo = (period - 1) * 30
            d_hi = period * 30 - 1
            active_in_period = 0
            for c in cids:
                ad = act_date_by_cid[c]
                if any(d_lo <= (pd - ad).days <= d_hi for pd in settled_dates_by_cid[c]):
                    active_in_period += 1
            pct = (Decimal(active_in_period) * Decimal("100") / Decimal(cohort_size)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            dashboard_rows.append(
                {
                    "cohort_month": cohort_month,
                    "tenure_period": str(period),
                    "companies_with_payment": str(active_in_period),
                    "retention_pct": f"{pct:.1f}",
                }
            )

    _write_csv(out_dir / "companies.csv", list(companies[0].keys()), companies)
    _write_csv(out_dir / "obligations.csv", list(obligations[0].keys()), obligations)
    _write_csv(out_dir / "payments.csv", list(payments[0].keys()), payments)
    _write_csv(out_dir / "payment_allocations.csv", ["payment_id", "obligation_id", "method", "allocated_at"], allocations)
    _write_csv(out_dir / "matching_sessions.csv", ["company_id", "session_date", "minutes", "payments_linked"], sessions)
    _write_csv(out_dir / "data_coverage.csv", ["company_id", "period_start", "period_end", "status", "reason"], coverage)
    _write_csv(out_dir / "monthly_economics.csv", list(economics[0].keys()), economics)
    _write_csv(out_dir / "dashboard_snapshot.csv", ["cohort_month", "tenure_period", "companies_with_payment", "retention_pct"], dashboard_rows)
    print(
        f"Generated mock 8-CSV packet in {out_dir}: "
        f"{len(companies)} companies (incl. E01–E12), {len(obligations):,} obligations, "
        f"{len(payments):,} payments, {len(dashboard_rows)} dashboard rows."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate high-fidelity mock 8-CSV packet.")
    parser.add_argument("--out", type=Path, default=Path("mock_data"))
    parser.add_argument("--companies", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate_synthetic_packet(args.out, n_companies=args.companies, seed=args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
