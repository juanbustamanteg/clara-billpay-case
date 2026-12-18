"""Command-line entry point for generating company_review.csv offline."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import List, Optional

from .metrics import compute_company_review, write_company_review
from .report_html import render_html_report
from .triage import compute_action_queue, write_action_queue


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Read the eight Clara BillPay Mexico CSV files and generate "
            "company_review.csv (Annex 1) plus optional Reconciliation Action Queue & HTML report."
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
        "--action-queue",
        type=Path,
        default=None,
        help="Optional output path for prioritized action_queue.csv (end-to-end feature)",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Optional output path for offline interactive billpay_report.html",
    )
    args = parser.parse_args(argv)

    rows = compute_company_review(args.data_dir)
    write_company_review(rows, args.output)

    counts = Counter(r["retention_state"] for r in rows)
    summary = ", ".join(f"{k}={counts[k]}" for k in sorted(counts))
    print(f"Wrote {len(rows)} companies to {args.output} ({summary})")

    if args.action_queue is not None or args.report is not None:
        queue_rows = compute_action_queue(args.data_dir, review_rows=rows)
        if args.action_queue is not None:
            write_action_queue(queue_rows, args.action_queue)
            q_counts = Counter(r["priority_tier"] for r in queue_rows)
            q_summary = ", ".join(f"{k}={q_counts[k]}" for k in sorted(q_counts))
            print(f"Wrote {len(queue_rows)} triage rows to {args.action_queue} ({q_summary})")
        if args.report is not None:
            render_html_report(rows, queue_rows, args.report)
            print(f"Wrote offline interactive HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
