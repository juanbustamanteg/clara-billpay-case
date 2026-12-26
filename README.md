<p align="left">
  <img src="assets/clara-logo-navy.svg" alt="Clara" height="28" />
</p>

# Clara BillPay Mexico (SPEI) — Product Lead Case Study

> **Prepared by:** Juan Bustamante (Product Lead Candidate, Payments Mexico)  
> **Runtime:** 100% offline, zero-dependency **Python 3.9+** (standard library only — no `pip install`, no virtual environment, no internet required)  
> **Data Cut:** Monday, July 6, 2026 — 09:00 CDMX (packet through July 5, 2026 23:59:59)  
> **Executive Deliverables Included in Repo:**  
> - **One-Page Investment Recommendation Memo (EN, strictly 1 page):** [`deliverables/BillPay-Mexico-One-Page-Memo.pdf`](deliverables/BillPay-Mexico-One-Page-Memo.pdf) ([Markdown](deliverables/BillPay-Mexico-One-Page-Memo.md))  
> - **Live-Session Companion Executive Deck (11 slides + Speaker Notes):** [`deliverables/BillPay-Mexico-Executive-Deck.pptx`](deliverables/BillPay-Mexico-Executive-Deck.pptx)

---

## 1. Product Lead Introduction — What We Found & What We Built

BillPay allows Clara's Mexican corporate customers to pay suppliers over **SPEI** using either their own funds (`OWN_FUNDS`) or their Clara credit line (`CREDIT_LINE`). Going into this exercise, the headline dashboard showed retention dropping around month 5 and flagged **50.4% of mature companies (`454 / 900`)** as inactive, prompting a proposal to revive the `FIN0_120` 0%-financing entry offer.

Before writing product code, we ran a holistic diagnostic across all **8 CSV files** (`1,200` companies, `68,866` obligations, `34,252` payments, `33,528` allocations, `923` manual matching sessions, `11,522` company-month P&Ls). Four product findings anchor everything in this repository:

1. **BillPay is a working-capital financing business, not a MXN 9 SPEI business:** In Q2 2026, **99.4% of gross margin (`MXN 7.80M`)** came from the `1.5%` net financing spread (`2.0%` fee − `0.5%` cost of funds). Net SPEI fees (`MXN 50.7K`) did not even cover Q2 support costs (`MXN 58.9K`).
2. **47.1% of the "inactive" alarm is measurement noise:** Under deterministic Annex 1 rules, only **240 / 900 (26.7%)** mature companies are truly `LAPSED`; the other **214** are `94 ACTIVE` (paid May–early June), `90 NOT_DUE` (bimonthly RCV/INFONAVIT, seasonal schools, between-project contractors), and `30 INSUFFICIENT_DATA` (expired/revoked SAT or ERP sync).
3. **The month-5 cliff is `FIN0_120`, not Fintech A:** `Sep–Dec 2025` offer cohorts plunged **-27.2 pp** from Period 4 to Period 5 (`83.6% → 56.4%`), vs. **-1.2 pp** for non-offer cohorts (`77.8% → 76.6%`). **56.7% (`170 / 300`)** of mature offer companies have negative lifetime contribution. Meanwhile, `OWN_FUNDS` volume stayed flat after Fintech A launched MXN 0 SPEI in April 2026.
4. **The real high-value churn driver is mid-market (`51+`) bulk reconciliation friction:** Mid-market generates **71% of Q2 contribution (`MXN 5.55M`)**, yet churn jumps **5.5x** once `not_auto_matched_share` crosses **15%** (`11.7%` lapsed at `0–15%` → `64.7%` at `15–30%` → `100%` at `≥30%`). `BULK_FILE | PROV_A` fails auto-matching **27.6%** of the time (next-day per-transfer detail arrives after the single-pass matcher runs) and multi-invoice payments fail **50.0%**. June's `BULK_FILE_V2` pilot cut unmatched rates to **1.3%** (`2.4%` on `PROV_A`, `0.0%` on `PROV_B`) and halved support contacts. Today, **152 `ACTIVE` accounts (`MXN 8.57M/yr`)** are actively bleeding share.

### Two-Quarter Strategic Bet (`32 / 72` Engineer-Weeks)
- **DO:** **Option A (Link Every Payment: Stage 1 + Stage 2 — 24 eng-wks)** + **Option F (Measurement & Controlled Experiment — 8 eng-wks)** = **MXN 1.116M** full imputed cost → **+MXN 1.03M** 12-month risk-adjusted net contribution (`~6.3 mo` payback).
- **LEAVE OUT:** **Option D** (negative-ROI promo repeat), **Option E** (redundant with UUID + next-day retry; adds `+MXN 0.50/tx` + contract re-sign friction), **Option B** (`DESKTOP_ERP` covers only `41.7%` of high-volume accounts and takes `8–12 wks` vendor cert), and **Option C** (Collections pilot: `-MXN 433K` net 12m on the same financial measure, `6–10w` Lending dependency, **plus a 5x financing-spread cannibalization risk** if incoming collections pay suppliers before touching the `1.5%` net-margin credit line).

---

## 2. Repository Contents — Core Product, Specs & Peripherals

Everything in this repository is organized into four clean layers so reviewers can inspect the deterministic Annex 1 engine, the end-to-end Senior PM feature, the product documentation, and the peripheral analysis/session tools independently:

### A. Core Product & Annex 1 Deterministic Engine (Zero ML/LLM)
| Path | Role |
|---|---|
| [`run.py`](run.py) | Single-command offline CLI entry point (works on any unseen 8-CSV folder). |
| [`billpay_review/metrics.py`](billpay_review/metrics.py) | **100% deterministic Annex 1 engine** computing the exact 5 columns of `company_review.csv` (`Decimal` + half-open datetime bounds; strictly isolated from any feature or model). |
| [`billpay_review/parser.py`](billpay_review/parser.py) | Strict UTF-8 CSV, ISO date/datetime, and `Decimal` parsing utilities. |
| [`billpay_review/cli.py`](billpay_review/cli.py) | CLI orchestrator connecting Annex 1 evaluation with optional end-to-end feature outputs. |

### B. End-to-End Senior PM Feature (Implements Option A Stage 1+2 & Option F)
| Path | Role |
|---|---|
| [`billpay_review/reconciliation.py`](billpay_review/reconciliation.py) | **1) Pre-Flight Bulk File V2 Validator:** validates bulk uploads against `obligations.csv` & `data_coverage.csv` *before* SPEI dispatch (blocks double-payments, batch duplicates, overpayments, supplier mismatch; supports multi-invoice bundles & PPD partial payments; suggests exact candidate UUIDs without auto-picking ties).<br>**2) Next-Day Reconciliation Retry Engine:** deterministic 3-pass post-settlement matcher (`1-to-1` → `2–3 invoice same-supplier bundle` → `partial flag`), cutting Q2 unmatched payments from **9.27% → 0.15%** (`812 / 825` recovered, zero ambiguous auto-links). |
| [`billpay_review/triage.py`](billpay_review/triage.py) | Real-data calibrated **At-Risk Account Queue** (`not_auto_matched_share_3m ≥ 15%` or `manual_matching_minutes ≥ 60`) for controlled Option F rollout. |
| [`billpay_review/report_html.py`](billpay_review/report_html.py) | **Clara-branded Offline HTML Workbench** (`billpay_workbench.html`, zero external CDNs) uniting True Retention KPIs, Pre-Flight Validator, Next-Day Retry Simulator, and searchable At-Risk Account Queue. |

### C. Product Documentation & Brand Assets
| Path | Role |
|---|---|
| [`docs/PRD-bulk-v2-reconciliation-engine.md`](docs/PRD-bulk-v2-reconciliation-engine.md) | Full Senior PM Product Requirements Document: data-backed problem statement, buyer/user personas & JTBD, scope in/out, **Mermaid End-to-End Happy Path diagram**, **12-row Edge Cases matrix**, Option F event instrumentation, SLOs & kill triggers. |
| [`docs/ARCHITECTURE-SPEI-RECONCILIATION.md`](docs/ARCHITECTURE-SPEI-RECONCILIATION.md) | **Payments Engineering Architecture:** formal Mermaid SPEI & Reconciliation state machine, 3-layer idempotency & double-debit prevention contract, async `PROV_A` (T+1) vs `PROV_B` architecture, and non-functional SLOs. |
| [`samples/sample_bulk_v2.csv`](samples/sample_bulk_v2.csv) | Ready-to-run sample bulk payment layout exercising happy-path, multi-invoice bundle, partial payment, missing UUID, duplicate, overpayment, and already-settled blocks. |
| [`assets/`](assets/) | Official Clara SVG & transparent PNG brand assets (`clara-logo-white.svg`, `clara-logo-navy.svg`, PNGs) embedded offline in the HTML Workbench, One-Page Memo, and companion slides. |

### D. Peripherals, Diagnostics & Automated Tests
| Path | Role |
|---|---|
| [`tests/test_company_review.py`](tests/test_company_review.py) | Regression tests for all 5 Annex 1 columns, precedence rules, half-open fractional-second boundaries, multi-allocations, and CLI execution. |
| [`tests/test_reconciliation.py`](tests/test_reconciliation.py) | End-to-end tests covering all Pre-Flight edge cases (already-settled block, batch duplicate, missing UUID candidate, ambiguity guardrail, Stage 2 multi-invoice bundle, partial payment, overpayment, coverage alert) + Next-Day Retry + live `ReconciliationConfig` tolerance override. |
| [`tests/test_triage.py`](tests/test_triage.py) | Unit tests for calibrated priority tiers, live `TriageConfig` threshold overrides, and offline HTML generation. |
| [`scripts/diagnose.py`](scripts/diagnose.py) | Peripheral diagnostic runner producing the full 8-CSV breakdown (retention states, `FIN0_120`, segments, providers, margin mix, and `E01–E12` cross-check). |
| [`scripts/company_dossier.py`](scripts/company_dossier.py) | Live-session peripheral (Session Block #2): prints an instant forensic timeline for any `company_id`. |
| [`scripts/financial_model.py`](scripts/financial_model.py) | Peripheral Annex 7 capacity & same-measure financial comparison model (Retention vs. Collections Pilot). |
| [`scripts/build_clara_deck.py`](scripts/build_clara_deck.py) | Peripheral generator for the Clara-branded 9-slide companion deck (`python-pptx`). |
| [`scripts/generate_synthetic_data.py`](scripts/generate_synthetic_data.py) | Seeded synthetic 8-CSV fixture generator for dry runs without real packet files. |

*(Companion deliverables sent alongside this repository: strictly **1-page English Executive Memo PDF** and **9-slide Clara-branded Companion Deck `.pptx`**. Local `data/` CSVs and generated outputs are `.gitignore`d so private packet data is never committed.)*

---

## 3. Quick Start (One Command, 100% Offline)

### A. Exact Annex 1 Evaluation Command (Any Unseen 8-CSV Folder)
```bash
python3 run.py --data-dir /path/to/unseen_data_folder --output company_review.csv
```

### B. Full End-to-End Pipeline (One Short Command via `--out-dir`)
```bash
python3 run.py --data-dir ./data --bulk-file samples/sample_bulk_v2.csv --out-dir ./outputs
```
*(Generates `company_review.csv`, `preflight_validation.csv`, `reconciliation_recovery.csv`, `action_queue.csv`, and the offline Clara HTML Workbench `billpay_workbench.html` in `./outputs/`. Omit `--bulk-file` to auto-generate a realistic batch from `data/obligations.csv`.)*

### C. Run Automated Test Suite (`13 tests in ~0.02s`, Offline)
```bash
python3 -m unittest discover -s tests -v
```

### D. Live-Session Peripherals
```bash
# Instant forensic timeline for any company_id (Session Block #2)
python3 scripts/company_dossier.py --data-dir ./data --company-id CMP-10041

# Full 8-CSV executive diagnostic
python3 scripts/diagnose.py --data-dir ./data
```

---

## 4. Deterministic Annex 1 Specification (`company_review.csv`)

| Column | Deterministic Rule (Cut: Mon 6 July 2026, 09:00 CDMX) | Real-Data Output (`n=1,200`) |
|---|---|---|
| `company_id` | One row per company in `companies.csv`. | `1,200` rows |
| `retention_state` | Strict precedence: (1) `IMMATURE` (`activated_at >= 2026-01-08 00:00:00`), (2) `ACTIVE` (`>=1` `SETTLED` payment in `[2026-05-01, 2026-07-06)`), (3) `INSUFFICIENT_DATA` (any day in `[2026-04-01, 2026-06-30]` outside a `COMPLETE` coverage period), (4) `NOT_DUE` (`<2` of Apr/May/Jun 2026 with `>=1` due obligation), (5) `LAPSED`. | `ACTIVE=540`, `LAPSED=240`, `NOT_DUE=90`, `INSUFFICIENT_DATA=30`, `IMMATURE=300` |
| `billpay_share_3m` | `sum(BILLPAY) / sum(BILLPAY + OUTSIDE)` for Q2 due obligations. 3 decimals; empty if denominator is 0. | Exact 3-decimal ratio |
| `not_auto_matched_share_3m` | Share of Q2 `SETTLED` payments with no `AUTO` allocation in `payment_allocations.csv` (counted by payments, using full packet as of cut including July links). 3 decimals; empty if none. | `9.27%` overall (`27.6%` `BULK_FILE\|PROV_A`) |
| `contribution_3m_mxn` | Sum of `contribution_mxn` for April, May, and June 2026. 2 decimals, no thousands separator. | Total Q2: `MXN 7,791,420.78` |

---

## 5. AI Usage & Real-Data Verification Log (Session Block #4)

Per case rules (*"Use AI freely. What you cannot explain in the session does not count"*), AI accelerated scaffolding, diagnostics, and tests while every business assumption and edge case was audited against the real data:

| # | AI Output / Initial Assumption | Human Audit Finding & Action Taken |
|---|---|---|
| 1 | **Blind 30% Unmatched Threshold (`triage.py` v1):** Early draft before CSV receipt set `high_unmatched_share = 0.300`. | **Discarded & Recalibrated:** Real CSVs proved **100% of mature companies at `≥30%` had already churned** (`10/10`), while the true churn cliff begins at **15%** (`11.7%` → `64.7%` lapsed). Recalibrated to `0.150` and `60` manual minutes. |
| 2 | **Passive CS Action Queue as Sole Feature:** Initial AI scaffolding only exported a static triage CSV. | **Replaced End-to-End:** Wrote a Senior PM PRD (`docs/PRD-bulk-v2-reconciliation-engine.md`) with Happy Path & 12 edge cases, and built the **Pre-Flight Bulk File V2 Validator + Next-Day Reconciliation Retry Engine** (`billpay_review/reconciliation.py`). |
| 3 | **Closed Upper-Bound Timestamps (`metrics.py` v1):** Initial AI code used `<= 2026-06-30 23:59:59`. | **Corrected & Tested:** Switched to half-open intervals (`< 2026-07-01 00:00:00` and `< 2026-07-06 00:00:00`) with regression tests in `tests/test_company_review.py`. |
| 4 | **Option C Revenue Without Cannibalization:** Initial financial model treated Option C's `0.3%` collection fee as pure upside. | **Corrected:** Real margin mix showed **99.4% of gross margin** comes from the `1.5%` net financing spread; funding suppliers from collections *before* touching the credit line creates a **5x cannibalization risk** (`1.5% → 0.3%`). |
