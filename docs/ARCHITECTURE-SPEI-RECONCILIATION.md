# System Architecture & Payments State Machine — BillPay Mexico (SPEI)

- **Audience:** Payments Engineering, Staff/Principal Engineers, Operations, Finance & Product Leadership
- **Scope:** Option A (Stage 1 + Stage 2: Pre-Flight Bulk File V2 Validator & Next-Day Reconciliation Retry Engine) + Option F (Telemetry & Controlled Rollout)
- **Companion Spec:** [`PRD-bulk-v2-reconciliation-engine.md`](PRD-bulk-v2-reconciliation-engine.md)

---

## 1. End-to-End Payments & Reconciliation State Machine

Money movement and invoice reconciliation are **decoupled state machines** linked by an immutable `payment_id` and Banxico `clave_de_rastreo`. A reconciliation failure must never corrupt ledger balances, and a rejected SPEI payment must immediately release any pre-linked invoice obligation.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> DRAFT: Bulk CSV Uploaded
    DRAFT --> BLOCKED: Hard Pre-Flight Error (Already Paid / Duplicate / Overpay)
    DRAFT --> NEEDS_CONFIRMATION: Missing UUID (Exact Candidate Found)
    NEEDS_CONFIRMATION --> PRE_LINKED: Analyst 1-Click Confirm
    DRAFT --> PRE_LINKED: Valid UUID(s) Match (1-to-1 or Multi-Invoice)
    PRE_LINKED --> DISPATCHED: SPEI Sent (Idempotency Key Locked)
    DISPATCHED --> PENDING_PROVIDER: Awaiting Rail Confirmation
    PENDING_PROVIDER --> SETTLED: Provider Confirmed (CEP Available)
    PENDING_PROVIDER --> REJECTED: Rail Reject (MXN 0 Fee, Release Pre-Link)
    SETTLED --> AUTO_MATCHED: Pre-Linked UUID or Same-Day Match
    SETTLED --> RETRY_QUEUED: Legacy Unlinked (PROV_A T+1 Batch)
    RETRY_QUEUED --> AUTO_MATCHED: Deterministic 3-Pass Match (0% Ambiguity)
    RETRY_QUEUED --> MANUAL_EXCEPTION: Ambiguous Tie or No Candidate
    MANUAL_EXCEPTION --> MANUALLY_LINKED: Analyst Resolution in Exception UI
```

---

## 2. Idempotency & Double-Debit Prevention Contract

SPEI transfers in Mexico are **irrevocable once settled**. Three strict idempotency boundaries govern the pipeline:

| Boundary | Idempotency Key | Enforcement Mechanism | Failure Mode Prevented |
|---|---|---|---|
| **1. Pre-Flight Bulk Upload** | `SHA256(company_id + batch_id + obligation_ids)` | In-batch duplicate check (`ERR_DUPLICATE_IN_BATCH`) + live check against `obligations.settled_at` (`ERR_ALREADY_SETTLED`). | Uploading the same layout twice or paying an already-settled CFDI. |
| **2. SPEI Provider Dispatch** | `client_request_id = UUIDv5(payment_id)` | Stored in ledger *before* outbound HTTP/SFTP call to `PROV_A` or `PROV_B`. **Never auto-retry `PENDING_PROVIDER` or network timeouts** without polling final status via `clave_de_rastreo` / Banxico CEP. | Double SPEI debit on network timeout or provider latency spike. |
| **3. T+1 Reconciliation Replay** | `(payment_id, obligation_id)` unique constraint | Next-day retry engine filters out any `payment_id` with an existing `AUTO` or `MANUAL` allocation and any `obligation_id` already `AUTO`-allocated. Re-running on the same T+1 file is a **strict no-op**. | Duplicate ledger postings or overwriting manual accountant links. |

---

## 3. Asynchronous Provider Architecture (`PROV_A` vs. `PROV_B`)

| Dimension | Provider A (`OWN_FUNDS` Primary) | Provider B (`CREDIT_LINE` Primary) | Architectural Implication |
|---|---|---|---|
| **Cost / Settled Tx** | MXN 3.00 | MXN 3.50 | Keep `PROV_A` for own-funds (reject Option E migration). |
| **Statement Cadence** | 1 consolidated line per bulk batch same-day; **per-transfer detail file on T+1 business day** | 1 line per transfer same-day | Trigger Next-Day Retry via **event-driven file ingestion** (not fixed 24h cron) so Friday/holiday batches never miss retry. |
| **Test Environment** | **None** | Yes | All Stage 1+2 matching logic must be validated offline against deterministic fixture suites (`tests/test_reconciliation.py`) and shadow-run on historical T+1 files before production activation. |
| **Notice Before Changes** | 10 business days | 30 days | Decouple internal `ReconciliationConfig` & parser adapters behind a provider-agnostic interface so provider format changes require zero core-engine edits. |

---

## 4. Non-Functional SLOs & Engineering Guardrails

1. **Zero False-Positive Ledger Links (`0.0%` tolerance):** Any multi-candidate tie (2+ open obligations with identical amount/supplier) is **hard-routed to `EXCEPTION_AMBIGUOUS`**. Deterministic matching only — no probabilistic LLM/ML guessing on financial allocations.
2. **Pre-Flight Latency SLO:** `p99 < 500ms` for validating a 500-row bulk file against a company's open obligations (O(1) hash lookup by `obligation_id` and `(company_id, supplier_id)` index; bounded subset-sum `k ≤ 3`, `candidates ≤ 12` for Stage 2 bundles).
3. **Rejected Payment Isolation:** Payments with `status = REJECTED` incur **MXN 0.00 fee**, immediately release pre-linked obligations, and are strictly excluded from reconciliation and `not_auto_matched_share_3m`.
4. **SAT / ERP Sync Degradation:** A `DISCONNECTED` or `PARTIAL` coverage window never crashes pre-flight validation; instead it attaches a non-blocking `coverage_alert` banner prompting 1-click SAT `e.firma`/CIEC reconnection so missing CFDIs are explained rather than silently failing.
