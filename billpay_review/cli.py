"""Command-line entry point for generating company_review.csv offline."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import List, Optional

from .metrics import compute_company_review, write_company_review


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Read the eight Clara BillPay Mexico CSV files and generate "
            "company_review.csv with the five deterministic columns from Annex 1."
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
    args = parser.parse_args(argv)

    rows = compute_company_review(args.data_dir)
    write_company_review(rows, args.output)

    counts = Counter(r["retention_state"] for r in rows)
    summary = ", ".join(f"{k}={counts[k]}" for k in sorted(counts))
    print(f"Wrote {len(rows)} companies to {args.output} ({summary})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
