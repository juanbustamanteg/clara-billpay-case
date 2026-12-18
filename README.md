# Clara BillPay Mexico — Product Lead Case Study App

> **Offline, zero-dependency Python 3.9+ application** for the **Product Lead, BillPay Mexico (SPEI)** case study.
> Computes the five deterministic Annex 1 columns (`company_review.csv`) with zero ML/LLM involvement and ships an end-to-end **Reconciliation & Retention Action Queue** (`action_queue.csv` + interactive offline `billpay_report.html`).

---

## 1. Quick Start (One Command, Offline)

**Requirements:** Python **3.9+** (standard library only — no `pip install`, no virtual environment, and no internet connection required).

### Generate `company_review.csv` (Exact Annex 1 Evaluation Command)

Works on **any unseen folder** containing the eight CSV files with the same filenames and columns:

```bash
python3 run.py --data-dir /path/to/data_folder --output company_review.csv
```

### Run Full Pipeline + End-to-End Feature (Action Queue + Offline HTML Dashboard)

```bash
python3 run.py \
  --data-dir ./data \
  --output company_review.csv \
  --action-queue action_queue.csv \
  --report billpay_report.html
```

### Run Unit Tests (`<0.02s`, Offline)

```bash
python3 -m unittest discover -s tests -v
```

### Run Full Diagnostic & Single-Company Forensic Dossier (Live Session Helpers)

```bash
# Full cohort, FIN0_120, matching friction, provider, and E01–E12 diagnostic report
python3 scripts/diagnose.py --data-dir ./data

# Instant forensic timeline for any company_id (Session Block #2)
python3 scripts/company_dossier.py --data-dir ./data --company-id CMP-10041

# Annex 7 capacity & same-measure financial comparison (Retention vs. Option C)
python3 scripts/financial_model.py --contrib-at-risk 3000000
```

---

## 2. Deterministic Annex 1 Specification (`company_review.csv`)

The five required columns are computed **100% deterministically** in `billpay_review/metrics.py` using `Decimal` arithmetic (`ROUND_HALF_UP`) and exact half-open datetime bounds so fractional seconds at boundaries are never dropped. **No AI/ML model is used in any of these calculations.**

| Column | Deterministic Definition (Cut: Mon 6 July 2026, 09:00 CDMX; data through 5 July 2026 23:59:59) |
|---|---|
| `company_id` | One row per company in `companies.csv`. |
| `retention_state` | First matching rule in strict precedence order:<br>1. **`IMMATURE`**: `activated_at >= 2026-01-08 00:00:00`<br>2. **`ACTIVE`**: `>= 1` `SETTLED` payment with `created_at` in `[2026-05-01 00:00:00, 2026-07-06 00:00:00)`<br>3. **`INSUFFICIENT_DATA`**: any calendar day in `[2026-04-01, 2026-06-30]` (91 days) is not covered by a `COMPLETE` period in `data_coverage.csv` (inclusive endpoints)<br>4. **`NOT_DUE`**: fewer than 2 of `{2026-04, 2026-05, 2026-06}` have `>= 1` obligation with `due_at` in that month<br>5. **`LAPSED`**: everything else |
| `billpay_share_3m` | Among obligations with `due_at` in `[2026-04-01, 2026-06-30]` and `settled_channel` in `{BILLPAY, OUTSIDE}`: `sum(BILLPAY amount) / sum(BILLPAY + OUTSIDE amount)`. Formatted to **3 decimals**; empty string if denominator is zero. |
| `not_auto_matched_share_3m` | Among `SETTLED` payments with `created_at` in `[2026-04-01 00:00:00, 2026-07-01 00:00:00)`: share of payments with **no `AUTO` allocation** in `payment_allocations.csv` (counted by payments, not amount; includes allocations linked in July as of the cut). Formatted to **3 decimals**; empty string if none. |
| `contribution_3m_mxn` | Sum of `contribution_mxn` in `monthly_economics.csv` for April, May, and June 2026. Formatted to **2 decimals**, no thousands separator. |

---

## 3. End-to-End Feature: Reconciliation & Retention Action Queue

To let a Product Lead or Customer Success team immediately act on the two-quarter retention bet, the app includes an end-to-end triage engine (`billpay_review/triage.py`) and a self-contained offline dashboard (`billpay_review/report_html.py`):

- **Priority Tiers (`action_queue.csv`, sorted by tier & MXN at risk):**
  - `P1_AT_RISK_RECONCILIATION`: `ACTIVE` high-contribution (or declining `billpay_share_3m`) accounts experiencing high `not_auto_matched_share_3m` or manual matching minutes → *Migrate to `BULK_FILE_V2` (mandatory UUID) + enable next-day matcher retry before month-end close*.
  - `P2_LAPSED_RECON_WINBACK`: `LAPSED` accounts with positive historical contribution and `BULK_FILE` / `PROV_A` exposure → *Targeted CS win-back after Stage 1 fix (no price discount)*.
  - `P3_SAT_SYNC_RECOVERY`: `INSUFFICIENT_DATA` accounts with positive historical contribution → *Trigger SAT e.firma/CIEC or ERP reconnection workflow*.
  - `P4_MONITOR_OR_NO_ACTION`: `NOT_DUE` (explicitly excluded from win-back), `IMMATURE`, low-margin promo churn, or healthy `ACTIVE`.
- **Offline Interactive HTML Dashboard (`billpay_report.html`):** Single HTML file with embedded CSS/JS (zero external CDNs) featuring KPI summary cards, true retention chips, and real-time search/tier/state filters.
- **Live-Session Modifiability:** All triage thresholds live in the frozen `TriageConfig` dataclass (`min_contribution_mxn`, `high_unmatched_share`, `low_billpay_share`, `min_manual_minutes`), backed by unit tests in `tests/test_triage.py`.

### Dry Run Without Real Data (Synthetic Fixture)

```bash
python3 scripts/generate_synthetic_data.py --out /tmp/clara_synth --companies 80 --seed 42
python3 run.py \
  --data-dir /tmp/clara_synth \
  --output /tmp/clara_synth_out/company_review.csv \
  --action-queue /tmp/clara_synth_out/action_queue.csv \
  --report /tmp/clara_synth_out/billpay_report.html
```

---

## 4. AI Usage & Verification Log

Per the case study rules (*"Use AI freely. What you cannot explain in the session does not count"*), AI coding assistants were used to scaffold modules, tests, and analysis scripts while enforcing strict human verification:

| Area | How AI Was Used | What Was Manually Audited, Corrected, or Discarded |
|---|---|---|
| **Annex 1 Boundaries (`metrics.py`)** | Initial implementation used closed upper bounds (`<= 2026-06-30 23:59:59`). | **Caught & fixed:** Converted upper bounds to half-open intervals (`< 2026-07-01 00:00:00` and `< 2026-07-06 00:00:00`) so timestamps with fractional seconds are never silently dropped; added dedicated regression test in `test_company_review.py`. |
| **Coverage Gaps (`data_coverage.csv`)** | Initial parser skipped rows with blank `period_end`. | **Caught & fixed:** Added safe fallback to cut date (`2026-07-05`) if a `COMPLETE` period is left open-ended. |
| **Multi-Allocation Bulk Payments** | Risk of double-counting payments in `payment_allocations.csv` when one bulk payment covers multiple invoices. | **Verified & tested:** Indexed `AUTO` allocations by `payment_id` set so `not_auto_matched_share_3m` counts strictly by **unique settled payments** (tested with mixed `AUTO`+`MANUAL` and double `MANUAL` rows). |
| **Real-Data Audit (Pending CSVs)** | *(To be populated upon running `scripts/diagnose.py` on Clara's 8 CSVs)* | Document exact real-data AI hypotheses/outputs verified or discarded before final submission. |

---

## 5. Roadmap — Queued Next Features

- **Option 2 (Queued):** **Pre-Payment Bulk CSV UUID Validator & Next-Day Matcher Simulator** (`billpay_review/validators.py`) — validates uploaded bulk payment CSVs for valid CFDI UUIDs prior to SPEI dispatch and simulates post-retry auto-match recovery on `PROV_A` next-day detail files.

---

## 6. Repository Structure

```text
clara-billpay-case/
├── run.py                          # Single-command offline entry point
├── billpay_review/
│   ├── __init__.py
│   ├── __main__.py                 # Supports `python3 -m billpay_review`
│   ├── cli.py                      # CLI argument parser & pipeline orchestrator
│   ├── parser.py                   # Strict CSV, date/datetime, and Decimal parsing
│   ├── metrics.py                  # Deterministic 5-column Annex 1 engine (no LLM)
│   ├── triage.py                   # End-to-end Reconciliation Action Queue engine
│   └── report_html.py              # Self-contained offline interactive HTML generator
├── scripts/
│   ├── diagnose.py                 # Full 8-CSV executive diagnostic runner
│   ├── company_dossier.py          # Single-company forensic lookup (Session Block #2)
│   ├── financial_model.py          # Annex 7 capacity & same-measure ROI/payback model
│   └── generate_synthetic_data.py  # Seeded synthetic fixture for offline dry runs
├── tests/
│   ├── test_company_review.py      # Annex 1 rules, boundaries, multi-allocations, CLI
│   └── test_triage.py              # Action queue tiers, live threshold override, offline HTML
├── .gitignore
└── README.md
```
