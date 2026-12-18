#!/usr/bin/env python3
"""Annex 7 Financial Comparison & Capacity Model (Clara BillPay Mexico).

Compares Retention investments vs. Option C (Collections Pilot) using the EXACT
same financial measure:
    12-Month Risk-Adjusted Incremental Contribution (MXN)
    minus Full Imputed Cost (Eng-Weeks * MXN 28,000 + External Budget)
    -> Net 12m Value (MXN), ROI (%), and Payback Period (months).

Replace PLACEHOLDER retention baselines with real numbers from `diagnose.py`
as soon as the 8 CSV files arrive.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Dict, List, Tuple

# Exact Annex 7 squad capacity constraints (2 quarters: Q3–Q4 2026)
CAP_ENG_WEEKS = 72
CAP_ENG_PER_Q = 36
CAP_DESIGN_WEEKS = 12
CAP_DESIGN_PER_Q = 6
CAP_CS_HOURS = 160
CAP_EXTERNAL_MXN = 900_000
COST_PER_ENG_WEEK_MXN = 28_000


@dataclass(frozen=True)
class InvestmentOption:
    code: str
    name: str
    eng_weeks: int
    design_weeks: int
    cs_hours: int
    external_mxn: int
    notes: str

    @property
    def full_imputed_cost_mxn(self) -> int:
        return self.eng_weeks * COST_PER_ENG_WEEK_MXN + self.external_mxn


OPTIONS: Dict[str, InvestmentOption] = {
    "A": InvestmentOption(
        "A",
        "Link every payment to invoices (St. 1+2)",
        eng_weeks=24,
        design_weeks=4,
        cs_hours=60,
        external_mxn=180_000,
        notes="Mandatory UUID bulk + next-day retry (Prov A) + 1:N/partial matching.",
    ),
    "B": InvestmentOption(
        "B",
        "Desktop ERP family integration",
        eng_weeks=32,
        design_weeks=6,
        cs_hours=40,
        external_mxn=260_000,
        notes="Covers only 41% of >180d & >=7 ob/mo; 8-12w vendor certification.",
    ),
    "C": InvestmentOption(
        "C",
        "Closed-loop collections pilot (25 cos)",
        eng_weeks=16,
        design_weeks=2,
        cs_hours=30,
        external_mxn=150_000,
        notes="MXN 9M/mo at Q2 exit * 0.3% untested fee + SPEI; Lending dep 6-10w.",
    ),
    "D": InvestmentOption(
        "D",
        "Price & win-back (entry promo)",
        eng_weeks=8,
        design_weeks=2,
        cs_hours=40,
        external_mxn=240_000,
        notes="Repeats FIN0_120 structure (cost MXN 0.79M CoF + 3.2M foregone fees).",
    ),
    "E": InvestmentOption(
        "E",
        "Migrate own-funds Prov A -> Prov B",
        eng_weeks=14,
        design_weeks=1,
        cs_hours=30,
        external_mxn=120_000,
        notes="+MXN 0.50/payment permanent variable cost; requires new customer contracts.",
    ),
    "F": InvestmentOption(
        "F",
        "Measurement & retention experiment",
        eng_weeks=8,
        design_weeks=1,
        cs_hours=10,
        external_mxn=40_000,
        notes="Fixes dashboard retention illusion + instruments controlled rollout.",
    ),
}


def model_option_c_12m(
    monthly_collections_at_q2_exit_mxn: float = 9_000_000.0,
    collection_fee_rate: float = 0.003,
    fee_acceptance_prob: float = 0.60,
    lending_approval_prob: float = 0.75,
    monthly_spei_payments_at_exit: int = 1_500,
    spei_net_margin_mxn: float = 6.00,  # MXN 9 fee - MXN 3 Prov A
    ramp_months_equivalent: float = 7.5,  # 6m build/ramp in H2 2026 + 6m run-rate in H1 2027
) -> Tuple[float, float]:
    """Return (expected_12m_incremental_contrib_mxn, steady_state_monthly_contrib_mxn)."""
    steady_collection_fee = monthly_collections_at_q2_exit_mxn * collection_fee_rate * fee_acceptance_prob
    steady_spei_margin = monthly_spei_payments_at_exit * spei_net_margin_mxn
    # Lending dependency gates full credit-line loop; without it, only own-funds subset works
    steady_monthly = (steady_collection_fee + steady_spei_margin) * (0.5 + 0.5 * lending_approval_prob)
    return steady_monthly * ramp_months_equivalent, steady_monthly


def model_retention_option_a_12m(
    annualized_contrib_at_risk_mxn: float,
    churn_reduction_capture_rate: float = 0.45,
    support_savings_12m_mxn: float = 120_000.0,
    ramp_factor: float = 0.75,  # Stage 1 ships end of Q3; full impact in Q4 + H1 2027
) -> Tuple[float, float]:
    """Return (expected_12m_incremental_contrib_mxn, steady_state_monthly_contrib_mxn)."""
    steady_annual = annualized_contrib_at_risk_mxn * churn_reduction_capture_rate + support_savings_12m_mxn
    return steady_annual * ramp_factor, steady_annual / 12.0


def check_portfolio_capacity(codes: List[str]) -> Dict[str, object]:
    eng = sum(OPTIONS[c].eng_weeks for c in codes)
    des = sum(OPTIONS[c].design_weeks for c in codes)
    cs = sum(OPTIONS[c].cs_hours for c in codes)
    ext = sum(OPTIONS[c].external_mxn for c in codes)
    cost = sum(OPTIONS[c].full_imputed_cost_mxn for c in codes)
    fits = (
        eng <= CAP_ENG_WEEKS
        and des <= CAP_DESIGN_WEEKS
        and cs <= CAP_CS_HOURS
        and ext <= CAP_EXTERNAL_MXN
    )
    return {
        "codes": "+".join(codes),
        "eng": eng,
        "des": des,
        "cs": cs,
        "ext": ext,
        "cost": cost,
        "fits": fits,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Annex 7 financial comparison model.")
    parser.add_argument(
        "--contrib-at-risk",
        type=float,
        default=3_000_000.0,
        help="[PLACEHOLDER until CSVs arrive] Annualized MXN contribution at risk from reconciliation friction.",
    )
    parser.add_argument(
        "--support-savings",
        type=float,
        default=120_000.0,
        help="[PLACEHOLDER until CSVs arrive] Annual MXN support cost savings from auto-matching.",
    )
    args = parser.parse_args()

    print("=== ANNEX 7 — CAPACITY & FULL IMPUTED COST TABLE ===")
    print(f"Limits (2Q): Eng={CAP_ENG_WEEKS}w ({CAP_ENG_PER_Q}w/Q) | Design={CAP_DESIGN_WEEKS}w | CS={CAP_CS_HOURS}h | Ext=MXN {CAP_EXTERNAL_MXN:,}\n")
    for code, opt in OPTIONS.items():
        print(
            f"  {code}. {opt.name:<40} | Eng={opt.eng_weeks:>2}w Des={opt.design_weeks:>2}w "
            f"CS={opt.cs_hours:>3}h Ext={opt.external_mxn:>7,} | Total=MXN {opt.full_imputed_cost_mxn:>9,}"
        )

    print("\n=== SAME-MEASURE FINANCIAL COMPARISON: RETENTION (A+F) vs COLLECTIONS PILOT (C) ===")
    print(f"Input [PLACEHOLDER until real CSVs]: Annualized contribution at risk = MXN {args.contrib_at_risk:,.0f}\n")

    cost_af = OPTIONS["A"].full_imputed_cost_mxn + OPTIONS["F"].full_imputed_cost_mxn
    cost_c = OPTIONS["C"].full_imputed_cost_mxn

    scenarios = [
        ("BEAR", 0.30, 0.30, 0.50),
        ("BASE", 0.45, 0.60, 0.75),
        ("BULL", 0.60, 0.85, 0.90),
    ]
    for label, ret_capture, c_fee_acc, c_lend_prob in scenarios:
        ret_12m, ret_mo = model_retention_option_a_12m(
            args.contrib_at_risk,
            churn_reduction_capture_rate=ret_capture,
            support_savings_12m_mxn=args.support_savings,
        )
        c_12m, c_mo = model_option_c_12m(
            fee_acceptance_prob=c_fee_acc,
            lending_approval_prob=c_lend_prob,
        )
        ret_net = ret_12m - cost_af
        c_net = c_12m - cost_c
        ret_pb = (cost_af / ret_mo) if ret_mo > 0 else float("inf")
        c_pb = (cost_c / c_mo) if c_mo > 0 else float("inf")
        print(f"  [{label}]")
        print(
            f"    Retention (A+F, cost MXN {cost_af:>9,}): 12m Contrib=MXN {ret_12m:>10,.0f} | "
            f"Net=MXN {ret_net:>10,.0f} | ROI={100*ret_net/cost_af:>6.1f}% | Payback={ret_pb:>4.1f}m"
        )
        print(
            f"    Option C  (25c, cost MXN {cost_c:>9,}): 12m Contrib=MXN {c_12m:>10,.0f} | "
            f"Net=MXN {c_net:>10,.0f} | ROI={100*c_net/cost_c:>6.1f}% | Payback={c_pb:>4.1f}m"
        )

    print("\n=== CANDIDATE PORTFOLIO CAPACITY CHECK ===")
    for combo in [["A", "F"], ["A", "F", "C"], ["A", "B", "F"], ["A", "F", "E"]]:
        res = check_portfolio_capacity(combo)
        status = "FITS" if res["fits"] else "OVER CAPACITY"
        print(
            f"  {res['codes']:<8} -> Eng={res['eng']:>2}/{CAP_ENG_WEEKS}w | Des={res['des']:>2}/{CAP_DESIGN_WEEKS}w "
            f"| CS={res['cs']:>3}/{CAP_CS_HOURS}h | Ext={res['ext']:>7,}/{CAP_EXTERNAL_MXN:,} "
            f"| Imputed=MXN {res['cost']:>9,} | [{status}]"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
