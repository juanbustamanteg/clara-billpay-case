# Clara BillPay Mexico — Product Lead Case Study App

Offline, zero-dependency Python 3.9+ application for the **Product Lead, BillPay Mexico (SPEI)** case study.

## Quick Start (One Command, Offline)

Requirements: **Python 3.9+** (standard library only — no `pip install` or internet access required).

### 1. Generate `company_review.csv` (Exact 5 Deterministic Annex 1 Columns)

```bash
python3 run.py --data-dir ./data --output company_review.csv
```

### 2. Run Full Pipeline + End-to-End Feature (Action Queue + Offline Interactive HTML Report)

```bash
python3 run.py \
  --data-dir ./data \
  --output company_review.csv \
  --action-queue action_queue.csv \
  --report billpay_report.html
```

## Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Architecture

- `billpay_review/parser.py`: Strict CSV loading and timestamp/date/Decimal parsing.
- `billpay_review/metrics.py`: 100% deterministic calculation of the five Annex 1 columns (`company_id`, `retention_state`, `billpay_share_3m`, `not_auto_matched_share_3m`, `contribution_3m_mxn`). Does not depend on any ML/LLM model.
- `billpay_review/triage.py`: End-to-end **Reconciliation & Retention Action Queue** (`P1_AT_RISK_RECONCILIATION`, `P2_LAPSED_RECON_WINBACK`, `P3_SAT_SYNC_RECOVERY`, `P4_MONITOR_OR_NO_ACTION`) with configurable `TriageConfig` thresholds for easy live calibration.
- `billpay_review/report_html.py`: Generates a single self-contained, 100% offline interactive HTML dashboard (`billpay_report.html`) with search and priority/state filtering.
- `billpay_review/cli.py` & `run.py`: Single-command CLI interface that runs on any unseen folder with the same eight CSV files and columns.
- `scripts/diagnose.py`: Full diagnostic report across cohorts, `FIN0_120`, segments, matching friction, `PROV_A` vs `PROV_B`, and `E01–E12` interviewed companies.
- `scripts/company_dossier.py`: Single-company forensic lookup (`--company-id CMP-XXXXX`) for live panel deep dives.
- `scripts/financial_model.py`: Parameterized Annex 7 capacity & same-measure financial comparison model (Retention vs. Option C Collections Pilot).
- `scripts/generate_synthetic_data.py`: Seeded synthetic 8-CSV generator for offline dry runs (never committed to `./data`).
- `tests/test_company_review.py` & `tests/test_triage.py`: Unit tests covering Annex 1 rule precedence, fractional-second boundaries, multi-allocation bulk payments, triage prioritization, live threshold overrides, and offline HTML generation.

## Roadmap / Next Feature (In Queue)

- **Bulk File UUID Pre-Validator & Next-Day Matcher Simulator** (`billpay_review/validators.py`): pre-flight validation of uploaded bulk CSVs for mandatory CFDI UUIDs plus simulated post-retry auto-match lift.
