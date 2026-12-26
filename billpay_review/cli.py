"""Command-line entry point for Clara BillPay Mexico (Annex 1 + End-to-End Reconciliation Engine)."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import List, Optional

from .metrics import compute_company_review, write_company_review
from .parser import read_csv_rows
from .reconciliation import (
    PREFLIGHT_COLUMNS,
    RECOVERY_COLUMNS,
    build_demo_bulk_batch,
    simulate_next_day_retry,
    validate_bulk_file,
    write_csv,
)
from .report_html import render_html_report
from .triage import compute_action_queue, write_action_queue


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Read the eight Clara BillPay Mexico CSV files and generate "
            "company_review.csv (Annex 1) plus the End-to-End Bulk File V2 "
            "Pre-Flight Validator, Next-Day Reconciliation Engine, and Offline Workbench."
        )
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data"),
        help="Folder containing the eight CSV files (default: ./data)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("company_review.csv"),
        help="Destination path for company_review.csv (default: ./company_review.csv)",
    )
    parser.add_argument(
        "--bulk-file",
        type=Path,
        default=None,
        help="Optional BULK_FILE_V2 CSV to validate pre-flight (if omitted, runs a realistic demo batch from data-dir)",
    )
    parser.add_argument(
        "--preflight-out",
        type=Path,
        default=None,
        help="Optional output CSV for Pre-Flight Bulk File V2 validation results",
    )
    parser.add_argument(
        "--recovery-out",
        type=Path,
        default=None,
        help="Optional output CSV for Next-Day Reconciliation Retry Engine simulation",
    )
    parser.add_argument(
        "--action-queue",
        type=Path,
        default=None,
        help="Optional output CSV for calibrated At-Risk Action Queue",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Optional output HTML for offline interactive BillPay Reconciliation & Retention Workbench",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help=(
            "Shortcut: generate the full end-to-end suite (company_review.csv, preflight_validation.csv, "
            "reconciliation_recovery.csv, action_queue.csv, billpay_workbench.html) inside this directory."
        ),
    )
    args = parser.parse_args(argv)

    if args.out_dir is not None:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        if args.output == Path("company_review.csv"):
            args.output = args.out_dir / "company_review.csv"
        if args.preflight_out is None:
            args.preflight_out = args.out_dir / "preflight_validation.csv"
        if args.recovery_out is None:
            args.recovery_out = args.out_dir / "reconciliation_recovery.csv"
        if args.action_queue is None:
            args.action_queue = args.out_dir / "action_queue.csv"
        if args.report is None:
            args.report = args.out_dir / "billpay_workbench.html"

    # 1. Always compute exact deterministic Annex 1 company_review.csv (zero ML/LLM)
    rows = compute_company_review(args.data_dir)
    write_company_review(rows, args.output)

    counts = Counter(r["retention_state"] for r in rows)
    summary = ", ".join(f"{k}={counts[k]}" for k in sorted(counts))
    print(f"Wrote {len(rows)} companies to {args.output} ({summary})")

    run_preflight = args.preflight_out is not None or args.bulk_file is not None or args.report is not None
    run_recovery = args.recovery_out is not None or args.report is not None
    run_queue = args.action_queue is not None or args.report is not None

    preflight_rows: List[dict] = []
    if run_preflight:
        obligations = read_csv_rows(args.data_dir / "obligations.csv")
        coverage = read_csv_rows(args.data_dir / "data_coverage.csv")
        bulk_input = read_csv_rows(args.bulk_file) if args.bulk_file else build_demo_bulk_batch(args.data_dir)
        preflight_rows = validate_bulk_file(bulk_input, obligations, coverage)
        if args.preflight_out is not None:
            write_csv(preflight_rows, PREFLIGHT_COLUMNS, args.preflight_out)
            pf_counts = Counter(r["validation_status"] for r in preflight_rows)
            pf_summary = ", ".join(f"{k}={pf_counts[k]}" for k in sorted(pf_counts))
            print(f"Wrote {len(preflight_rows)} pre-flight validation rows to {args.preflight_out} ({pf_summary})")

    recovery_rows: List[dict] = []
    recovery_summary: dict = {}
    if run_recovery:
        recovery_rows, recovery_summary = simulate_next_day_retry(args.data_dir)
        if args.recovery_out is not None:
            write_csv(recovery_rows, RECOVERY_COLUMNS, args.recovery_out)
            print(
                f"Wrote {len(recovery_rows)} next-day retry rows to {args.recovery_out} "
                f"(unmatched {recovery_summary['unmatched_rate_before_pct']}% -> "
                f"{recovery_summary['unmatched_rate_after_pct']}%, "
                f"recovered={recovery_summary['recovered_total']}/{recovery_summary['q2_unmatched_before']})"
            )

    queue_rows: List[dict] = []
    if run_queue:
        queue_rows = compute_action_queue(args.data_dir, review_rows=rows)
        if args.action_queue is not None:
            write_action_queue(queue_rows, args.action_queue)
            q_counts = Counter(r["priority_tier"] for r in queue_rows)
            q_summary = ", ".join(f"{k}={q_counts[k]}" for k in sorted(q_counts))
            print(f"Wrote {len(queue_rows)} triage rows to {args.action_queue} ({q_summary})")

    if args.report is not None:
        render_html_report(
            rows,
            queue_rows,
            args.report,
            preflight_rows=preflight_rows,
            recovery_rows=recovery_rows,
            recovery_summary=recovery_summary,
        )
        print(f"Wrote offline interactive HTML workbench to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
