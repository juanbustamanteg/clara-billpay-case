# Clara BillPay Mexico — Product Lead Case Study App

Offline, zero-dependency Python 3.9+ application for the **Product Lead, BillPay Mexico (SPEI)** case study.

## Quick Start (One Command, Offline)

Requirements: **Python 3.9+** (standard library only — no `pip install` or internet access required).

```bash
python3 run.py --data-dir ./data --output company_review.csv
```

Or as a module:

```bash
python3 -m billpay_review --data-dir /path/to/unseen_data_folder --output company_review.csv
```

## Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Architecture

- `billpay_review/parser.py`: Strict CSV loading and timestamp/date/Decimal parsing.
- `billpay_review/metrics.py`: 100% deterministic calculation of the five Annex 1 columns (`company_id`, `retention_state`, `billpay_share_3m`, `not_auto_matched_share_3m`, `contribution_3m_mxn`). Does not depend on any ML/LLM model.
- `billpay_review/cli.py` & `run.py`: Single-command CLI interface that works on any unseen folder with the same eight CSV files and columns.
- `tests/test_company_review.py`: Unit tests covering rule precedence, boundary timestamps, coverage gaps, bulk payments with multiple allocations, empty denominators, and formatting.

## Next Step (Pending Data Packet)

Once the eight CSV files arrive, we will:
1. Verify exact column names against the real CSV headers (especially `monthly_economics.csv`).
2. Run full diagnostic analysis on cohorts, `FIN0_120`, matching friction, `BULK_FILE_V2`, Provider A vs B, and investment options.
3. Build the end-to-end feature tied to the two-quarter product bet.
