"""Unit tests for the Reconciliation & Retention Action Queue and offline HTML report."""

from __future__ import annotations

import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from billpay_review.cli import main as cli_main
from billpay_review.triage import TriageConfig, compute_action_queue
from tests.test_company_review import _write_csv


def _create_triage_packet(base: Path) -> None:
    _write_csv(
        base / "companies.csv",
        ["company_id", "activated_at", "employee_band", "erp_type"],
        [
            {"company_id": "C_P1", "activated_at": "2025-08-01", "employee_band": "251+", "erp_type": "DESKTOP_ERP"},
            {"company_id": "C_P2", "activated_at": "2025-07-01", "employee_band": "51-250", "erp_type": "CLOUD_ERP"},
            {"company_id": "C_P3", "activated_at": "2025-06-01", "employee_band": "11-50", "erp_type": "NONE"},
            {"company_id": "C_NOTDUE", "activated_at": "2025-06-01", "employee_band": "11-50", "erp_type": "NONE"},
        ],
    )
    _write_csv(
        base / "data_coverage.csv",
        ["company_id", "period_start", "period_end", "status", "reason"],
        [
            {"company_id": "C_P1", "period_start": "2026-04-01", "period_end": "2026-06-30", "status": "COMPLETE", "reason": ""},
            {"company_id": "C_P2", "period_start": "2026-04-01", "period_end": "2026-06-30", "status": "COMPLETE", "reason": ""},
            {"company_id": "C_P3", "period_start": "2026-04-01", "period_end": "2026-05-01", "status": "COMPLETE", "reason": ""},
            {"company_id": "C_NOTDUE", "period_start": "2026-04-01", "period_end": "2026-06-30", "status": "COMPLETE", "reason": ""},
        ],
    )
    _write_csv(
        base / "obligations.csv",
        ["obligation_id", "company_id", "due_at", "amount_mxn", "settled_channel"],
        [
            {"obligation_id": "O1", "company_id": "C_P2", "due_at": "2026-04-15", "amount_mxn": "1000", "settled_channel": "OUTSIDE"},
            {"obligation_id": "O2", "company_id": "C_P2", "due_at": "2026-05-15", "amount_mxn": "1000", "settled_channel": "OUTSIDE"},
            {"obligation_id": "O3", "company_id": "C_NOTDUE", "due_at": "2026-05-17", "amount_mxn": "500", "settled_channel": "OUTSIDE"},
        ],
    )
    _write_csv(
        base / "payments.csv",
        ["payment_id", "company_id", "created_at", "origin", "provider", "status", "amount_mxn"],
        [
            {"payment_id": "P1", "company_id": "C_P1", "created_at": "2026-05-10 10:00:00", "origin": "BULK_FILE", "provider": "PROV_A", "status": "SETTLED", "amount_mxn": "50000"},
            {"payment_id": "P2", "company_id": "C_P2", "created_at": "2026-02-10 10:00:00", "origin": "BULK_FILE", "provider": "PROV_A", "status": "SETTLED", "amount_mxn": "40000"},
        ],
    )
    _write_csv(
        base / "payment_allocations.csv",
        ["payment_id", "obligation_id", "method", "allocated_at"],
        [],
    )
    _write_csv(
        base / "matching_sessions.csv",
        ["company_id", "session_date", "minutes", "payments_linked"],
        [{"company_id": "C_P1", "session_date": "2026-05-29", "minutes": "45", "payments_linked": "12"}],
    )
    _write_csv(
        base / "monthly_economics.csv",
        ["company_id", "month", "contribution_mxn"],
        [
            {"company_id": "C_P1", "month": "2026-05", "contribution_mxn": "3200.00"},
            {"company_id": "C_P2", "month": "2026-02", "contribution_mxn": "4500.00"},
            {"company_id": "C_P3", "month": "2026-01", "contribution_mxn": "1200.00"},
        ],
    )
    _write_csv(base / "dashboard_snapshot.csv", ["cohort_month"], [])


class TestTriageFeature(unittest.TestCase):
    def test_triage_prioritization_and_sorting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data"
            data_dir.mkdir()
            _create_triage_packet(data_dir)

            queue = compute_action_queue(data_dir)
            self.assertEqual([r["company_id"] for r in queue], ["C_P1", "C_P2", "C_P3", "C_NOTDUE"])
            by_id = {r["company_id"]: r for r in queue}

            self.assertEqual(by_id["C_P1"]["priority_tier"], "P1_AT_RISK_RECONCILIATION")
            self.assertEqual(by_id["C_P1"]["risk_score_mxn"], "12800.00")
            self.assertEqual(by_id["C_P1"]["manual_matching_minutes"], "45.0")

            self.assertEqual(by_id["C_P2"]["priority_tier"], "P2_LAPSED_RECON_WINBACK")
            self.assertEqual(by_id["C_P3"]["priority_tier"], "P3_SAT_SYNC_RECOVERY")
            self.assertEqual(by_id["C_NOTDUE"]["priority_tier"], "P4_MONITOR_OR_NO_ACTION")

    def test_custom_threshold_override_for_live_change(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data"
            data_dir.mkdir()
            _create_triage_packet(data_dir)

            # Raising min_contribution_mxn above 3200 demotes C_P1 out of P1
            strict_cfg = TriageConfig(min_contribution_mxn=Decimal("5000.00"))
            queue = compute_action_queue(data_dir, config=strict_cfg)
            by_id = {r["company_id"]: r for r in queue}
            self.assertEqual(by_id["C_P1"]["priority_tier"], "P4_MONITOR_OR_NO_ACTION")

    def test_cli_generates_review_queue_and_offline_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            data_dir = tmp_path / "data"
            data_dir.mkdir()
            _create_triage_packet(data_dir)

            rev_csv = tmp_path / "company_review.csv"
            q_csv = tmp_path / "action_queue.csv"
            rep_html = tmp_path / "billpay_report.html"

            rc = cli_main(
                [
                    "--data-dir", str(data_dir),
                    "--output", str(rev_csv),
                    "--action-queue", str(q_csv),
                    "--report", str(rep_html),
                ]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(rev_csv.is_file())
            self.assertTrue(q_csv.is_file())
            self.assertTrue(rep_html.is_file())

            with q_csv.open("r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
                self.assertEqual(len(rows), 4)

            html_text = rep_html.read_text(encoding="utf-8")
            self.assertIn("C_P1", html_text)
            self.assertNotIn("https://", html_text)  # 100% offline, zero external CDN


if __name__ == "__main__":
    unittest.main()
