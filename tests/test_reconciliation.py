"""Unit tests for the Bulk File V2 Pre-Flight Validator & Next-Day Reconciliation Engine."""

import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from billpay_review.cli import main
from billpay_review.reconciliation import (
    ReconciliationConfig,
    simulate_next_day_retry,
    validate_bulk_file,
)


def _write_csv(path: Path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


class TestReconciliationEngine(unittest.TestCase):
    def setUp(self):
        self.obligations = [
            {
                "obligation_id": "OBL-1",
                "company_id": "C1",
                "supplier_id": "SUP-A",
                "amount_mxn": "1000.00",
                "settled_at": "",
            },
            {
                "obligation_id": "OBL-2",
                "company_id": "C1",
                "supplier_id": "SUP-A",
                "amount_mxn": "2500.00",
                "settled_at": "",
            },
            {
                "obligation_id": "OBL-3",
                "company_id": "C1",
                "supplier_id": "SUP-B",
                "amount_mxn": "500.00",
                "settled_at": "",
            },
            {
                "obligation_id": "OBL-4",
                "company_id": "C1",
                "supplier_id": "SUP-B",
                "amount_mxn": "500.00",
                "settled_at": "",
            },
            {
                "obligation_id": "OBL-PAID",
                "company_id": "C1",
                "supplier_id": "SUP-A",
                "amount_mxn": "800.00",
                "settled_at": "2026-05-01 10:00:00",
            },
        ]
        self.coverage = [
            {
                "company_id": "C1",
                "source": "SAT_SYNC",
                "period_start": "2026-04-01",
                "period_end": "2026-06-30",
                "status": "PARTIAL",
                "reason": "SYNC_ERROR",
            }
        ]

    def test_preflight_happy_path_and_all_edge_cases(self):
        bulk = [
            # 1. Exact READY with coverage alert
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "1000.00", "obligation_ids": "OBL-1"},
            # 2. Duplicate in same batch -> BLOCKED
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "1000.00", "obligation_ids": "OBL-1"},
            # 3. Missing UUID with single exact unpaid candidate (OBL-2) -> NEEDS_UUID_CONFIRMATION
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "2500.00", "obligation_ids": ""},
            # 4. Missing UUID with 2 identical-amount unpaid invoices -> AMBIGUOUS_CANDIDATES (never auto-pick)
            {"company_id": "C1", "supplier_id": "SUP-B", "amount_mxn": "500.00", "obligation_ids": ""},
            # 5. Stage 2 multi-invoice bundle (OBL-3 + OBL-4 = 1000.00) -> READY_MULTI_INVOICE
            {"company_id": "C1", "supplier_id": "SUP-B", "amount_mxn": "1000.00", "obligation_ids": "OBL-3;OBL-4"},
            # 6. Already settled -> BLOCKED (double payment prevented)
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "800.00", "obligation_ids": "OBL-PAID"},
            # 7. Overpayment -> BLOCKED
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "3000.00", "obligation_ids": "OBL-2"},
            # 8. Supplier mismatch -> BLOCKED (checked before partial claims OBL-2)
            {"company_id": "C1", "supplier_id": "SUP-WRONG", "amount_mxn": "2500.00", "obligation_ids": "OBL-2"},
            # 9. Partial payment -> WARN_PARTIAL_PAYMENT
            {"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "1200.00", "obligation_ids": "OBL-2"},
        ]
        res = validate_bulk_file(bulk, self.obligations, self.coverage)
        self.assertEqual(res[0]["validation_status"], "READY")
        self.assertEqual(res[0]["coverage_alert"], "PARTIAL:SYNC_ERROR")
        self.assertEqual(res[1]["error_or_warning_code"], "ERR_DUPLICATE_IN_BATCH")
        self.assertEqual(res[2]["validation_status"], "NEEDS_UUID_CONFIRMATION")
        self.assertEqual(res[2]["suggested_obligation_ids"], "OBL-2")
        self.assertEqual(res[3]["validation_status"], "AMBIGUOUS_CANDIDATES")
        self.assertEqual(res[4]["validation_status"], "READY_MULTI_INVOICE")
        self.assertEqual(res[5]["error_or_warning_code"], "ERR_ALREADY_SETTLED")
        self.assertEqual(res[6]["error_or_warning_code"], "ERR_OVERPAYMENT")
        self.assertEqual(res[7]["error_or_warning_code"], "ERR_SUPPLIER_OR_COMPANY_MISMATCH")
        self.assertEqual(res[8]["validation_status"], "WARN_PARTIAL_PAYMENT")

    def test_next_day_retry_stage1_stage2_and_ambiguity_guardrail(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _write_csv(
                d / "obligations.csv",
                ["obligation_id", "company_id", "obligation_type", "supplier_id", "source",
                 "issued_at", "due_at", "due_source", "amount_mxn", "settled_at", "settled_channel", "channel_source"],
                [
                    ["O1", "C1", "SUPPLIER_INVOICE", "S1", "SAT_SYNC", "2026-04-01", "2026-05-01", "ERP", "1000.00", "", "", ""],
                    ["O2", "C1", "SUPPLIER_INVOICE", "S2", "SAT_SYNC", "2026-04-02", "2026-05-02", "ERP", "400.00", "", "", ""],
                    ["O3", "C1", "SUPPLIER_INVOICE", "S2", "SAT_SYNC", "2026-04-03", "2026-05-03", "ERP", "600.00", "", "", ""],
                    ["O4", "C1", "SUPPLIER_INVOICE", "S3", "SAT_SYNC", "2026-04-04", "2026-05-04", "ERP", "750.00", "", "", ""],
                    ["O5", "C1", "SUPPLIER_INVOICE", "S4", "SAT_SYNC", "2026-04-05", "2026-05-05", "ERP", "750.00", "", "", ""],
                ],
            )
            _write_csv(
                d / "payments.csv",
                ["payment_id", "company_id", "created_at", "origin", "batch_id", "funding", "provider", "amount_mxn", "status", "fee_mxn"],
                [
                    ["P1", "C1", "2026-05-01 10:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "1000.00", "SETTLED", "9.00"],
                    ["P2", "C1", "2026-05-02 10:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "1000.00", "SETTLED", "9.00"],
                    ["P3", "C1", "2026-05-04 10:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "750.00", "SETTLED", "9.00"],
                ],
            )
            _write_csv(
                d / "payment_allocations.csv",
                ["allocation_id", "payment_id", "obligation_id", "allocated_mxn", "method", "allocated_at"],
                [],
            )

            rows, summary = simulate_next_day_retry(d)
            by_pid = {r["payment_id"]: r for r in rows}
            # P1 matches O1 (1-to-1 Stage 1)
            self.assertEqual(by_pid["P1"]["retry_outcome"], "RECOVERED_STAGE1_1TO1")
            self.assertEqual(by_pid["P1"]["matched_obligation_ids"], "O1")
            # P2 matches O2 + O3 (Stage 2 same-supplier bundle since O1 was claimed)
            self.assertEqual(by_pid["P2"]["retry_outcome"], "RECOVERED_STAGE2_BUNDLE")
            self.assertEqual(by_pid["P2"]["matched_obligation_ids"], "O2;O3")
            # P3 has two 750.00 obligations -> MUST NOT auto-link (safety guardrail)
            self.assertEqual(by_pid["P3"]["retry_outcome"], "EXCEPTION_AMBIGUOUS")
            self.assertEqual(summary["recovered_total"], 2)
            self.assertEqual(summary["remaining_exceptions"], 1)

    def test_live_config_tolerance_override(self):
        bulk = [{"company_id": "C1", "supplier_id": "SUP-A", "amount_mxn": "1000.50", "obligation_ids": "OBL-1"}]
        strict = validate_bulk_file(bulk, self.obligations, self.coverage, config=ReconciliationConfig(amount_tolerance_mxn=Decimal("0.01")))
        relaxed = validate_bulk_file(bulk, self.obligations, self.coverage, config=ReconciliationConfig(amount_tolerance_mxn=Decimal("1.00")))
        self.assertEqual(strict[0]["error_or_warning_code"], "ERR_OVERPAYMENT")
        self.assertEqual(relaxed[0]["validation_status"], "READY")

    def test_next_day_retry_is_idempotent_and_ignores_rejected_payments(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _write_csv(
                d / "obligations.csv",
                ["obligation_id", "company_id", "obligation_type", "supplier_id", "source",
                 "issued_at", "due_at", "due_source", "amount_mxn", "settled_at", "settled_channel", "channel_source"],
                [["O1", "C1", "SUPPLIER_INVOICE", "S1", "SAT_SYNC", "2026-04-01", "2026-05-01", "ERP", "1000.00", "", "", ""]],
            )
            _write_csv(
                d / "payments.csv",
                ["payment_id", "company_id", "created_at", "origin", "batch_id", "funding", "provider", "amount_mxn", "status", "fee_mxn"],
                [
                    ["P_REJ", "C1", "2026-05-01 09:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "1000.00", "REJECTED", "0.00"],
                    ["P_OK", "C1", "2026-05-01 10:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "1000.00", "SETTLED", "9.00"],
                ],
            )
            _write_csv(
                d / "payment_allocations.csv",
                ["allocation_id", "payment_id", "obligation_id", "allocated_mxn", "method", "allocated_at"],
                [],
            )
            run1_rows, run1_sum = simulate_next_day_retry(d)
            run2_rows, run2_sum = simulate_next_day_retry(d)
            # Idempotent across repeated T+1 replays
            self.assertEqual(run1_rows, run2_rows)
            self.assertEqual(run1_sum, run2_sum)
            # REJECTED payment never enters reconciliation and never steals O1 from P_OK
            self.assertEqual(len(run1_rows), 1)
            self.assertEqual(run1_rows[0]["payment_id"], "P_OK")
            self.assertEqual(run1_rows[0]["retry_outcome"], "RECOVERED_STAGE1_1TO1")

    def test_multi_invoice_bundle_penny_tolerance(self):
        bulk = [{"company_id": "C1", "supplier_id": "SUP-B", "amount_mxn": "1000.01", "obligation_ids": "OBL-3;OBL-4"}]
        res = validate_bulk_file(bulk, self.obligations, self.coverage)
        self.assertEqual(res[0]["validation_status"], "READY_MULTI_INVOICE")

    def test_cli_out_dir_generates_full_suite_in_one_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "data"
            out = Path(tmp) / "outputs"
            d.mkdir()
            _write_csv(d / "companies.csv", ["company_id", "activated_at", "acquisition_channel", "offer_code", "offer_ends_at", "industry", "state", "employee_band", "finance_team_size", "erp_type", "has_own_funds_account", "credit_line_mxn", "analytics_consent"], [["C1", "2025-05-01 10:00:00", "SALES", "", "", "RETAIL", "CDMX", "51-250", "3", "CLOUD_ERP", "Y", "500000", "Y"]])
            _write_csv(d / "obligations.csv", ["obligation_id", "company_id", "obligation_type", "supplier_id", "source", "issued_at", "due_at", "due_source", "amount_mxn", "settled_at", "settled_channel", "channel_source"], [["O1", "C1", "SUPPLIER_INVOICE", "S1", "SAT_SYNC", "2026-04-01", "2026-05-01", "ERP", "1000.00", "", "", ""]])
            _write_csv(d / "payments.csv", ["payment_id", "company_id", "created_at", "origin", "batch_id", "funding", "provider", "amount_mxn", "status", "fee_mxn"], [["P1", "C1", "2026-05-01 10:00:00", "BULK_FILE", "B1", "OWN_FUNDS", "PROV_A", "1000.00", "SETTLED", "9.00"]])
            _write_csv(d / "payment_allocations.csv", ["allocation_id", "payment_id", "obligation_id", "allocated_mxn", "method", "allocated_at"], [])
            _write_csv(d / "matching_sessions.csv", ["session_id", "company_id", "started_at", "minutes", "payments_linked"], [])
            _write_csv(d / "data_coverage.csv", ["company_id", "source", "period_start", "period_end", "status", "reason"], [["C1", "SAT_SYNC", "2026-04-01", "2026-06-30", "COMPLETE", ""]])
            _write_csv(d / "monthly_economics.csv", ["company_id", "month", "settled_payments", "credit_funded_mxn", "payment_fee_revenue_mxn", "financing_fee_revenue_mxn", "cost_of_funds_mxn", "provider_cost_mxn", "support_contacts", "support_cost_mxn", "contribution_mxn"], [["C1", "2026-05", "1", "0", "9", "0", "0", "3", "0", "0", "6"]])
            _write_csv(d / "dashboard_snapshot.csv", ["cohort_month", "tenure_period", "cohort_size", "companies_with_payment", "retention_pct", "metric_version"], [])

            rc = main(["--data-dir", str(d), "--out-dir", str(out)])
            self.assertEqual(rc, 0)
            for fname in ("company_review.csv", "preflight_validation.csv", "reconciliation_recovery.csv", "action_queue.csv", "billpay_workbench.html"):
                self.assertTrue((out / fname).is_file(), f"Missing {fname}")


if __name__ == "__main__":
    unittest.main()
