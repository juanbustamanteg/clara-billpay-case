"""Allow invoking the package via `python3 -m billpay_review`."""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
