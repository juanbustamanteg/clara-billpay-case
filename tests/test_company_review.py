"""Synthetic unit tests for deterministic Annex 1 company_review.csv rules."""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path
from typing import Dict, List

from billpay_review.cli import main as cli_main
from billpay_review.metrics import compute_company_review


def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _create_synthetic_packet(base: Path) -> None:
    """Create a minimal 8-CSV packet testing every Annex 1 rule and edge case."""
    # Companies:
    # C_IMMATURE: activated exactly on 2026-01-08 00:00:00 -> IMMATURE (even if active)
    # C_ACTIVE: activated 2025-10-01, settled payment on 2026-07-05 23:59:59 -> ACTIVE
    # C_INSUFF: activated 2025-09-01, no May-Jul settled payment, missing 1 day in June -> INSUFFICIENT_DATA
    # C_NOT_DUE: activated 2025-08-01, complete Q2 coverage (split across 2 adjacent periods), only 1 due month -> NOT_DUE
    # C_LAPSED: activated 2025-07-01, complete Q2 coverage, 2 due months, only REJECTED payment in May -> LAPSED
    _write_csv(
        base / "companies.csv",
        ["company_id", "activated_at"],
        [
            {"company_id": "C_IMMATURE", "activated_at": "2026-01-08 00:00:00"},
            {"company_id": "C_ACTIVE", "activated_at": "2025-10-01 12:00:00"},
            {"company_id": "C_INSUFF", "activated_at": "2025-09-01 09:00:00"},
            {"company_id": "C_NOT_DUE", "activated_at": "2025-08-01 09:00:00"},
            {"company_id": "C_LAPSED", "activated_at": "2025-07-01 09:00:00"},
        ],
    )

    _write_csv(
        base / "data_coverage.csv",
        ["company_id", "period_start", "period_end", "status", "reason"],
        [
            # C_INSUFF has COMPLETE until 2026-06-29, missing 2026-06-30
            {
                "company_id": "C_INSUFF",
                "period_start": "2026-04-01",
                "period_end": "2026-06-29",
                "status": "COMPLETE",
                "reason": "",
            },
            {
                "company_id": "C_INSUFF",
                "period_start": "2026-06-30",
                "period_end": "2026-06-30",
                "status": "PARTIAL",
                "reason": "SAT_EXPIRED",
            },
            # C_NOT_DUE covered across two contiguous COMPLETE periods
            {
                "company_id": "C_NOT_DUE",
                "period_start": "2026-03-15",
                "period_end": "2026-05-15",
                "status": "COMPLETE",
                "reason": "",
            },
            {
                "company_id": "C_NOT_DUE",
                "period_start": "2026-05-16",
                "period_end": "2026-07-05",
                "status": "COMPLETE",
                "reason": "",
            },
            # C_LAPSED fully covered
            {
                "company_id": "C_LAPSED",
                "period_start": "2026-04-01",
                "period_end": "2026-06-30",
                "status": "COMPLETE",
                "reason": "",
            },
        ],
    )

    _write_csv(
        base / "obligations.csv",
        ["obligation_id", "company_id", "due_at", "amount_mxn", "settled_channel"],
        [
            # C_ACTIVE: 300 BILLPAY + 100 OUTSIDE + 500 UNKNOWN (excluded) -> 300/400 = 0.750
            {
                "obligation_id": "O1",
                "company_id": "C_ACTIVE",
                "due_at": "2026-04-10",
                "amount_mxn": "300.00",
                "settled_channel": "BILLPAY",
            },
            {
                "obligation_id": "O2",
                "company_id": "C_ACTIVE",
                "due_at": "2026-05-10",
                "amount_mxn": "100.00",
                "settled_channel": "OUTSIDE",
            },
            {
                "obligation_id": "O3",
                "company_id": "C_ACTIVE",
                "due_at": "2026-06-10",
                "amount_mxn": "500.00",
                "settled_channel": "UNKNOWN",
            },
            # C_NOT_DUE: only 1 month in Q2 (May) -> NOT_DUE
            {
                "obligation_id": "O4",
                "company_id": "C_NOT_DUE",
                "due_at": "2026-05-17",
                "amount_mxn": "1000.00",
                "settled_channel": "",
            },
            # C_LAPSED: 2 months in Q2 (April and June), both OUTSIDE -> billpay_share_3m = 0.000
            {
                "obligation_id": "O5",
                "company_id": "C_LAPSED",
                "due_at": "2026-04-20",
                "amount_mxn": "250.00",
                "settled_channel": "OUTSIDE",
            },
            {
                "obligation_id": "O6",
                "company_id": "C_LAPSED",
                "due_at": "2026-06-20",
                "amount_mxn": "250.00",
                "settled_channel": "OUTSIDE",
            },
        ],
    )

    _write_csv(
        base / "payments.csv",
        ["payment_id", "company_id", "created_at", "status", "amount_mxn"],
        [
            # C_IMMATURE has a settled payment in June, but IMMATURE rule comes first
            {
                "payment_id": "P_IMM",
                "company_id": "C_IMMATURE",
                "created_at": "2026-06-01 10:00:00",
                "status": "SETTLED",
                "amount_mxn": "100.00",
            },
            # C_ACTIVE: 3 Q2 settled payments (1 AUTO linked in July, 1 MANUAL, 1 unlinked) -> not_auto = 2/3 = 0.667
            # plus 1 July payment that counts for ACTIVE but NOT for Q2 not_auto_matched_share_3m
            {
                "payment_id": "P_A1",
                "company_id": "C_ACTIVE",
                "created_at": "2026-04-01 00:00:00",
                "status": "SETTLED",
                "amount_mxn": "100.00",
            },
            {
                "payment_id": "P_A2",
                "company_id": "C_ACTIVE",
                "created_at": "2026-04-15 12:00:00",
                "status": "SETTLED",
                "amount_mxn": "200.00",
            },
            {
                "payment_id": "P_A3",
                "company_id": "C_ACTIVE",
                "created_at": "2026-06-30 23:59:59",
                "status": "SETTLED",
                "amount_mxn": "50.00",
            },
            {
                "payment_id": "P_A4_JUL",
                "company_id": "C_ACTIVE",
                "created_at": "2026-07-05 23:59:59",
                "status": "SETTLED",
                "amount_mxn": "75.00",
            },
            # C_LAPSED: REJECTED payment in May does NOT make it ACTIVE and does NOT count in not_auto_matched
            {
                "payment_id": "P_LAP_REJ",
                "company_id": "C_LAPSED",
                "created_at": "2026-05-15 10:00:00",
                "status": "REJECTED",
                "amount_mxn": "250.00",
            },
        ],
    )

    _write_csv(
        base / "payment_allocations.csv",
        ["payment_id", "obligation_id", "method", "allocated_at"],
        [
            # P_A1 linked AUTO in July (still counts as AUTO at cut!)
            {
                "payment_id": "P_A1",
                "obligation_id": "O1",
                "method": "AUTO",
                "allocated_at": "2026-07-02 09:00:00",
            },
            # P_A2 linked MANUAL -> counts as not_auto_matched
            {
                "payment_id": "P_A2",
                "obligation_id": "O1",
                "method": "MANUAL",
                "allocated_at": "2026-04-20 09:00:00",
            },
        ],
    )

    _write_csv(
        base / "monthly_economics.csv",
        ["company_id", "month", "contribution_mxn"],
        [
            {"company_id": "C_ACTIVE", "month": "2026-03", "contribution_mxn": "999.99"},
            {"company_id": "C_ACTIVE", "month": "2026-04", "contribution_mxn": "100.10"},
            {"company_id": "C_ACTIVE", "month": "2026-05", "contribution_mxn": "200.20"},
            {"company_id": "C_ACTIVE", "month": "2026-06", "contribution_mxn": "-50.05"},
            {"company_id": "C_LAPSED", "month": "2026-04", "contribution_mxn": "-120.00"},
        ],
    )

    # Empty valid headers for the remaining two files in the 8-file packet
    _write_csv(
        base / "matching_sessions.csv",
        ["company_id", "session_date", "minutes", "payments_linked"],
        [],
    )
    _write_csv(
        base / "dashboard_snapshot.csv",
        ["cohort_month", "tenure_period", "companies_with_payment", "retention_pct"],
        [],
    )


class TestCompanyReview(unittest.TestCase):
    def test_annex1_rules_and_formatting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data"
            data_dir.mkdir()
            _create_synthetic_packet(data_dir)

            rows = compute_company_review(data_dir)
            by_id = {r["company_id"]: r for r in rows}

            self.assertEqual(len(rows), 5)

            # Precedence: IMMATURE beats ACTIVE
            self.assertEqual(by_id["C_IMMATURE"]["retention_state"], "IMMATURE")
            self.assertEqual(by_id["C_IMMATURE"]["billpay_share_3m"], "")
            self.assertEqual(by_id["C_IMMATURE"]["not_auto_matched_share_3m"], "1.000")
            self.assertEqual(by_id["C_IMMATURE"]["contribution_3m_mxn"], "0.00")

            # ACTIVE + billpay_share + not_auto_matched + contribution_3m
            self.assertEqual(by_id["C_ACTIVE"]["retention_state"], "ACTIVE")
            self.assertEqual(by_id["C_ACTIVE"]["billpay_share_3m"], "0.750")
            self.assertEqual(by_id["C_ACTIVE"]["not_auto_matched_share_3m"], "0.667")
            self.assertEqual(by_id["C_ACTIVE"]["contribution_3m_mxn"], "250.25")

            # INSUFFICIENT_DATA due to 1 missing day (2026-06-30)
            self.assertEqual(by_id["C_INSUFF"]["retention_state"], "INSUFFICIENT_DATA")

            # NOT_DUE with contiguous coverage across 2 rows and only 1 due month
            self.assertEqual(by_id["C_NOT_DUE"]["retention_state"], "NOT_DUE")

            # LAPSED with REJECTED payment ignored and negative contribution
            self.assertEqual(by_id["C_LAPSED"]["retention_state"], "LAPSED")
            self.assertEqual(by_id["C_LAPSED"]["billpay_share_3m"], "0.000")
            self.assertEqual(by_id["C_LAPSED"]["not_auto_matched_share_3m"], "")
            self.assertEqual(by_id["C_LAPSED"]["contribution_3m_mxn"], "-120.00")

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data_dir = tmp_path / "data"
            data_dir.mkdir()
            _create_synthetic_packet(data_dir)
            out_csv = tmp_path / "company_review.csv"

            rc = cli_main(["--data-dir", str(data_dir), "--output", str(out_csv)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_csv.is_file())

            with out_csv.open("r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                self.assertEqual(
                    reader.fieldnames,
                    [
                        "company_id",
                        "retention_state",
                        "billpay_share_3m",
                        "not_auto_matched_share_3m",
                        "contribution_3m_mxn",
                    ],
                )
                self.assertEqual(len(list(reader)), 5)

    def test_edge_cases_fractional_seconds_multi_allocations_and_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "data"
            base.mkdir()
            # C_EDGE1: activated 2026-01-07 23:59:59.999 (NOT immature), DISCONNECTED coverage,
            # but has a SETTLED payment on 2026-07-05 23:59:59.500 -> ACTIVE beats INSUFFICIENT_DATA.
            # Also has 2 Q2 settled payments:
            #   P_MIXED: 1 AUTO + 1 MANUAL allocation -> counts as AUTO-matched
            #   P_DOUBLE_MAN: 2 MANUAL allocations -> counts ONCE as not_auto_matched (share = 1/2 = 0.500)
            _write_csv(
                base / "companies.csv",
                ["company_id", "activated_at"],
                [{"company_id": "C_EDGE1", "activated_at": "2026-01-07 23:59:59.999"}],
            )
            _write_csv(
                base / "data_coverage.csv",
                ["company_id", "period_start", "period_end", "status", "reason"],
                [
                    {
                        "company_id": "C_EDGE1",
                        "period_start": "2026-04-01",
                        "period_end": "2026-06-30",
                        "status": "DISCONNECTED",
                        "reason": "SAT_REVOKED",
                    }
                ],
            )
            _write_csv(
                base / "obligations.csv",
                ["obligation_id", "company_id", "due_at", "amount_mxn", "settled_channel"],
                [],
            )
            _write_csv(
                base / "payments.csv",
                ["payment_id", "company_id", "created_at", "status", "amount_mxn"],
                [
                    {
                        "payment_id": "P_MIXED",
                        "company_id": "C_EDGE1",
                        "created_at": "2026-06-30 23:59:59.999",
                        "status": "SETTLED",
                        "amount_mxn": "500.00",
                    },
                    {
                        "payment_id": "P_DOUBLE_MAN",
                        "company_id": "C_EDGE1",
                        "created_at": "2026-04-10 08:00:00",
                        "status": "SETTLED",
                        "amount_mxn": "300.00",
                    },
                    {
                        "payment_id": "P_JUL_FRAC",
                        "company_id": "C_EDGE1",
                        "created_at": "2026-07-05 23:59:59.500",
                        "status": "SETTLED",
                        "amount_mxn": "100.00",
                    },
                ],
            )
            _write_csv(
                base / "payment_allocations.csv",
                ["payment_id", "obligation_id", "method", "allocated_at"],
                [
                    {
                        "payment_id": "P_MIXED",
                        "obligation_id": "O1",
                        "method": "AUTO",
                        "allocated_at": "2026-07-01 10:00:00",
                    },
                    {
                        "payment_id": "P_MIXED",
                        "obligation_id": "O2",
                        "method": "MANUAL",
                        "allocated_at": "2026-07-02 10:00:00",
                    },
                    {
                        "payment_id": "P_DOUBLE_MAN",
                        "obligation_id": "O3",
                        "method": "MANUAL",
                        "allocated_at": "2026-04-12 10:00:00",
                    },
                    {
                        "payment_id": "P_DOUBLE_MAN",
                        "obligation_id": "O4",
                        "method": "MANUAL",
                        "allocated_at": "2026-04-12 10:05:00",
                    },
                ],
            )
            _write_csv(
                base / "monthly_economics.csv",
                ["company_id", "month", "contribution_mxn"],
                [],
            )
            _write_csv(base / "matching_sessions.csv", ["company_id"], [])
            _write_csv(base / "dashboard_snapshot.csv", ["cohort_month"], [])

            rows = compute_company_review(base)
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row["retention_state"], "ACTIVE")
            self.assertEqual(row["not_auto_matched_share_3m"], "0.500")
            self.assertEqual(row["contribution_3m_mxn"], "0.00")

    def test_missing_required_file_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                compute_company_review(Path(tmp))


if __name__ == "__main__":
    unittest.main()
