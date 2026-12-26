# PRD — Bulk File V2 Pre-Flight Validator & Next-Day Reconciliation Engine

- **Author:** Juan Bustamante (Product Lead Candidate, Payments Mexico)
- **Product:** Clara BillPay Mexico (SPEI)
- **Initiative:** Q3–Q4 2026 Two-Quarter Bet — **Option A (Link Every Payment: Stage 1 + Stage 2)** + **Option F (Measurement & Controlled Rollout)**
- **Status:** Spec Approved for End-to-End Prototype & Live Demo
- **Data Basis:** All baseline figures computed deterministically from Clara's 8-CSV packet (cut: Monday 6 July 2026, 09:00 CDMX).

---

## 1. Problem Statement & Business Context (Evidence-Backed)

BillPay's headline dashboard reports **50.4% inactivity** among mature companies (`454 / 900`) and a sharp **month-5 retention drop**. Holistic analysis of the 8-CSV dataset proves that:

1. **99.4% of BillPay's Q2 gross margin comes from credit-line financing** (`MXN 7.80M` net financing spread vs. `MXN 50.7K` net SPEI fee margin, which does not even cover `MXN 58.9K` in Q2 support costs).
2. **47.1% of the "inactive" alarm is measurement noise** (`94 ACTIVE` paid in May–early June, `90 NOT_DUE`, `30 INSUFFICIENT_DATA`), and the month-5 cliff is driven by the **`FIN0_120` entry offer** (`-27.2 pp` from Period 4 to Period 5; `170 / 300` mature offer companies have negative lifetime contribution).
3. **The true high-value retention problem is reconciliation friction in mid-market (`51+` employees) bulk payers:**
   - **81 lapsed non-offer mid-market accounts** represent **MXN 3.86M/year** in lost annualized contribution (75% of all non-offer lapsed run-rate).
   - Among mature non-offer accounts, churn jumps **5.5x** once `not_auto_matched_share` crosses **15%** (`11.7%` lapsed at `0–15%` → `64.7%` lapsed at `15–30%` → `100%` lapsed at `≥30%`).
   - **Root cause:** `BULK_FILE` payments lack mandatory CFDI UUIDs, and `PROV_A` delivers per-transfer detail the next business day while Clara's matcher only runs **once** at confirmation. In Q2 2026, `BULK_FILE | PROV_A` failed auto-matching **27.6%** of the time (`316/1,143`) and `BULK_FILE | PROV_B` failed **13.5%** (`214/1,580`), while multi-invoice payments failed **50.0%** (`11/22`).
   - **Proven signal:** June's `BULK_FILE_V2` pilot (32 companies, 31 mid-market) cut unmatched rates to **1.3%** (`1/76`; `2.4%` on `PROV_A`, `0.0%` on `PROV_B`) and halved monthly support contacts (`18.5 → 9.0/mo`).
   - **Live revenue at risk:** **152 currently `ACTIVE` accounts** (`not_auto_matched_share_3m ≥ 15%` or `≥ 60` manual matching minutes in Q2) generate **MXN 2.14M/quarter (MXN 8.57M annualized)** and are already losing `-5.0 pp` to `-7.6 pp` of `billpay_share` from Q1 to Q2.

---

## 2. Target Users & Jobs-to-be-Done (JTBD)

| Persona | Segment | Role in Decision | Primary Job-to-be-Done | Current Pain Point |
|---|---|---|---|---|
| **AP Analyst / Treasury Operator** | Mid-Market (`51–250`, `251+`) | Daily/Weekly User | Upload weekly bulk SPEI layouts and close the month with every payment linked to its CFDI invoice in minutes, not hours. | Uploads `BULK_FILE` without UUIDs → `PROV_A` settles as a single batch line → manual matching takes hours at month-end (`E06`). |
| **Controller / Finance Director** | Mid-Market (`51+`) | Economic Buyer | Use Clara's credit line to optimize working capital **without** breaking accounting reconciliation or ERP audit trails. | Loves credit line (`E02`), but abandons BillPay when unlinked payments force manual ERP capture. |
| **Customer Success & Ops Lead** | Internal Clara | Rollout Operator | Identify high-value `ACTIVE` accounts crossing the 15% unmatched cliff and migrate them to `BULK_FILE_V2` before silent churn becomes `LAPSED`. | Today only hears about friction when big accounts call support at month-end. |

---

## 3. Product Scope (End-to-End Feature)

### In Scope (MVP — Implemented in Repo)
1. **Stage 1 — Pre-Flight Bulk File V2 Validator (Before SPEI Dispatch):**
   - Validates every row of an uploaded bulk payment file against the company's live `obligations.csv` and `data_coverage.csv` **before** money moves.
   - Enforces CFDI/obligation reference (`obligation_id` / UUID) or deterministically proposes exact candidate obligations (`supplier_id` + `amount_mxn` + unpaid) for 1-click confirmation.
   - Detects and blocks hard errors before dispatch: already-settled obligations (double-payment risk), duplicate rows in the same batch, invalid/negative amounts, or supplier mismatch.
   - Flags soft warnings: partial payments, multi-invoice bundles (Stage 2 split), overpayments, and `DISCONNECTED`/`PARTIAL` SAT/ERP coverage.
2. **Stage 1 + Stage 2 — Next-Day Reconciliation Retry Engine (Post-Settlement):**
   - Deterministically re-runs matching on `SETTLED` Q2 payments with no `AUTO` allocation once next-day per-transfer detail arrives (`PROV_A`) or for multi-invoice bulk payments (`PROV_A` & `PROV_B`):
     - **Pass 1 (1-to-1 Retry):** Matches single-invoice unmatched payments to open/same-supplier obligations by exact amount (within tolerance) and date window.
     - **Pass 2 (Multi-Invoice Bundle — Stage 2):** Matches 1 payment covering 2–3 obligations of the same supplier whose amounts sum exactly to `amount_mxn`.
     - **Pass 3 (Partial Payment Flag — Stage 2):** Flags payments smaller than a single open obligation of the same supplier for partial allocation confirmation.
   - Outputs exact **Before vs. After `not_auto_matched_share_3m`** and MXN contribution protected.
3. **Calibrated At-Risk Account Workbench (Option F Measurement Integration):**
   - Uses real-data thresholds (`not_auto_matched_share_3m ≥ 15%` OR `manual_matching_minutes ≥ 60`) to surface the exact **152 `ACTIVE` accounts (MXN 8.57M annualized)** for controlled Treatment/Control rollout of `BULK_FILE_V2`.
4. **100% Deterministic Annex 1 Core (`company_review.csv`):**
   - Strictly isolated from the feature; computes the exact 5 Annex 1 columns with zero ML/LLM involvement.

### Explicitly Out of Scope (Not Built in Q3–Q4)
- Native `DESKTOP_ERP` connectors (Option B: 32 eng-wks, 8–12 wk vendor cert, only 41.7% of high-volume accounts).
- `PROV_A → PROV_B` forced account migration (Option E: redundant once UUID + next-day retry ships; adds `+MXN 0.50/tx` and contract re-sign friction).
- Re-launching `FIN0_120` price discounts (Option D: negative LTV).
- Collections pilot (Option C: deferred due to 6–10 wk Lending dependency, untested 0.3% fee, and 5x financing-spread cannibalization risk).
- LLM/probabilistic fuzzy matching for financial ledger postings (accounting reconciliation must remain deterministic and auditable).

---

## 4. End-to-End Happy Path & System Flow

```mermaid
flowchart TD
    A["AP Analyst uploads Bulk Payment CSV (BULK_FILE_V2)"] --> B["Pre-Flight Validator loads company obligations & SAT/ERP coverage"]
    B --> C{"Row-level Validation"}
    C -->|"Hard Error: Already Paid / Duplicate / Invalid Amount / Supplier Mismatch"| D["BLOCK Row — Return Actionable Error Code (No SPEI Sent)"]
    C -->|"Missing UUID, Exact Unpaid Candidate Found"| E["NEEDS_CONFIRMATION — Propose Exact CFDI UUID (1-Click Accept)"]
    C -->|"Valid UUID + Exact Match (1-to-1 or Multi-Invoice Bundle)"| F["READY — Pre-Link Payment to Obligation(s)"]
    E -->|"User Confirms Candidate"| F
    F --> G["Dispatch SPEI via PROV_A (Own Funds) or PROV_B (Credit Line)"]
    G --> H{"Provider Confirmation & Settlement"}
    H -->|"REJECTED"| I["No Charge (MXN 0), Release Pre-Link, Notify AP Analyst to Retry"]
    H -->|"SETTLED + Pre-Linked UUID"| J["AUTO Allocation Recorded Immediately (0% Manual Work)"]
    H -->|"SETTLED Legacy/Unlinked (e.g., PROV_A Batch)"| K["Next-Day Detail File Arrives (T+1 Business Day)"]
    K --> L["Next-Day Matcher Retry Engine: Pass 1 (1-to-1) -> Pass 2 (2-3 Invoice Bundle) -> Pass 3 (Partial Flag)"]
    L -->|"Deterministic Match Found"| J
    L -->|"Ambiguous / Multiple Identical Sums"| M["Route to Exception Matching Screen with Ranked Candidates"]
    J --> N["Export Reconciled Ledger (UUID + Clave de Rastreo) for ERP / Accountant"]
```

---

## 5. Edge Cases & Failure Modes Matrix

| # | Category | Edge Case | Expected System Behavior | Risk Prevented |
|---|---|---|---|---|
| 1 | **Pre-Flight** | **Already-settled obligation** (`settled_at` non-empty, `BILLPAY` or `OUTSIDE`) | **BLOCK** row (`ERR_ALREADY_SETTLED`) before SPEI dispatch. Never allow silent double payment. | Duplicate supplier disbursements & Treasury disputes. |
| 2 | **Pre-Flight** | **Duplicate obligation in same bulk file** | **BLOCK** duplicate row (`ERR_DUPLICATE_IN_BATCH`). | Accidental double SPEI inside one upload. |
| 3 | **Pre-Flight** | **Missing UUID, 1 exact unpaid candidate** (same `supplier_id` + `amount_mxn`) | Flag `NEEDS_UUID_CONFIRMATION` and surface exact candidate `obligation_id` for 1-click lock. | Eliminates manual post-hoc matching without guessing silently. |
| 4 | **Pre-Flight** | **Missing UUID, ≥2 identical-amount unpaid invoices** for same supplier | Flag `AMBIGUOUS_CANDIDATES` — list candidate IDs & due dates; require analyst selection. **Never auto-pick arbitrarily.** | Misallocated CFDI payments & broken SAT Complemento de Pago (PPD). |
| 5 | **Pre-Flight** | **Multi-invoice bundle** (1 SPEI paying 2–3 invoices of same supplier) | Accept comma/semicolon-separated UUIDs (`OBL-1;OBL-2`); verify `sum(obligations) == payment_amount` (`READY_MULTI_INVOICE`). | Solves Stage 2 (`50%` failure rate on Q2 multi-invoice payments). |
| 6 | **Pre-Flight** | **Partial payment** (`payment_amount < obligation_amount`) | Flag `WARN_PARTIAL_PAYMENT` (allowed with explicit confirmation; links partial allocation). | Prevents false rejection of legitimate installment payments (PPD). |
| 7 | **Pre-Flight** | **Overpayment** (`payment_amount > obligation_amount`) | **BLOCK** (`ERR_OVERPAYMENT`) unless explicitly split across multiple UUIDs. | Prevents fat-finger typos (e.g., extra zero on SPEI). |
| 8 | **Pre-Flight** | **SAT/ERP coverage is `DISCONNECTED` or `PARTIAL`** | Display non-blocking banner (`WARN_COVERAGE_GAP`) prompting SAT `e.firma`/CIEC reconnect so missing CFDIs don't cause false mismatches. | Explains why a valid invoice isn't in Clara's inbox (`E12`). |
| 9 | **Post-Settlement** | **Rejected SPEI payment (`status=REJECTED`)** | Excluded from matching & fee billing (`MXN 0`); pre-link released so retry succeeds cleanly. | Avoids locking an unpaid invoice to a failed payment. |
| 10 | **Post-Settlement** | **`PROV_A` next-day detail delay / weekend** | Retry scheduler triggers on file arrival (`T+1` business day) rather than fixed 24h clock; idempotent by `payment_id`. | Prevents missed retries on Friday/holiday batches. |
| 11 | **Post-Settlement** | **July allocation for June payment** | Annex 1 uses full packet as of cut (`2026-07-06 09:00`); retry engine never overwrites an existing `AUTO` or `MANUAL` allocation. | Preserves auditability and Annex 1 consistency. |
| 12 | **Analytics** | **`analytics_consent = N` (29.2% of companies)** | Never assume `0` manual minutes means `0` friction; trigger risk alert on `not_auto_matched_share_3m ≥ 15%` independently of `matching_sessions.csv`. | Prevents blind spots on non-consented mid-market accounts. |

---

## 6. Success Metrics, Guardrails & Kill Triggers (Option F)

| Type | Metric | Baseline (Q2 2026) | Q4 Target | Guardrail / Kill Trigger |
|---|---|---|---|---|
| **Primary (North Star)** | Mid-market (`51+`) `not_auto_matched_share_3m` on `BULK_FILE` | `19.5%` overall (`27.6%` `PROV_A`, `13.5%` `PROV_B`) | `< 4.0%` | **Pivot trigger:** If Stage 1 fails to drop `not_auto_matched_share` below `8%` within 6 weeks of rollout, pause Stage 2 and audit template UX. |
| **Business Outcome** | Mid-market `LAPSED` rate (controlled Treatment vs. Control) | `34.5%` (`51-250`), `32.8%` (`251+`) | `-8 to -12 pp` reduction in Treatment vs. Control | **Kill trigger:** No directional lift in `billpay_share_3m` or retention after 1 full quarter despite `<5%` unmatched rate. |
| **Operational** | Monthly support contacts & manual matching minutes per active bulk payer | `18.5` contacts/mo in pilot pre-V2; `795 hrs` manual matching | `-50%` support contacts & `-60%` manual minutes | Support cost must remain `< 0.8%` of net financing margin. |
| **Safety Guardrail** | False-positive auto-matches (wrong invoice linked) | `0.0%` target | `0.0%` (strict deterministic matching only) | Any `>0.1%` misallocation rate triggers immediate rollback of retry rule. |
| **Safety Guardrail** | Bulk file checkout abandonment rate | Baseline measured via Option F | `< 5%` increase in drop-off | If mandatory UUID causes `>10%` upload abandonment, allow 1-click "Assign Candidate UUID" before hard-blocking. |

---

## 7. Option F Event Instrumentation & Non-Negotiable Payments SLOs

To guarantee causal measurement during Q3's controlled rollout (even for the `29.2%` of accounts with `analytics_consent = N`, where backend payment telemetry provides 100% coverage), Engineering will emit five structured backend events:

| Event Name | Trigger | Key Properties | Metric Powered |
|---|---|---|---|
| `bulk_preflight_validated` | Bulk CSV submitted to validator | `company_id`, `batch_id`, `row_count`, `ready_count`, `blocked_count`, `needs_uuid_count`, `latency_ms` | Upload abandonment guardrail & error-code distribution |
| `bulk_uuid_candidate_accepted` | Analyst clicks 1-click suggested UUID | `company_id`, `obligation_id`, `match_type` (`1to1` / `bundle`) | Proves 1-click mitigation eliminates manual folio typing |
| `next_day_retry_completed` | T+1 provider detail file processed | `provider`, `payments_scanned`, `recovered_s1`, `recovered_s2`, `ambiguous_count`, `idempotent_skips` | Primary North Star (`not_auto_matched_share_3m < 4%`) |
| `reconciliation_exception_resolved` | Analyst links ambiguous payment in UI | `company_id`, `payment_id`, `resolution_seconds` | Operational efficiency (-60% manual matching minutes) |
| `sat_sync_reconnected` | Customer restores `DISCONNECTED` SAT/ERP | `company_id`, `source`, `days_disconnected` | Coverage health (`INSUFFICIENT_DATA` recovery) |

**Non-Negotiable Engineering SLOs** (see [`ARCHITECTURE-SPEI-RECONCILIATION.md`](ARCHITECTURE-SPEI-RECONCILIATION.md)):
- **False-positive auto-links:** `0.0%` (strict deterministic matching; ties always route to `EXCEPTION_AMBIGUOUS`).
- **Pre-flight validation latency:** `p99 < 500ms` for a 500-row batch.
- **T+1 retry idempotency:** `100%` (re-running on the same provider file produces zero duplicate allocations).

