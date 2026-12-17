#!/usr/bin/env python3
"""One-command runner for Clara BillPay Mexico company_review.csv."""

from __future__ import annotations

import sys

from billpay_review.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
