# BillPay Mexico: Two-Quarter Investment Recommendation
**To:** Payments Leadership, Clara | **From:** Juan Bustamante | **Date:** July 6, 2026

**The Ask:** Approve **32 of 72 engineer-weeks** (**MXN 1.116M** imputed cost) for **Automated Reconciliation (Option A, Stages 1+2)** and **True Retention Measurement & Experimentation (Option F)** across Q3–Q4 2026, and **reject reviving last year's 0% financing promo**. Leave out Desktop ERP (B), Price promos (D), and Provider migration (E), and defer Collections (C) to 2027.

## 1. The Problem
Leadership is reacting to a dashboard flagging **50.4% of mature companies (`454/900`)** as inactive and a month-5 retention drop by considering a new 0% financing offer. That diagnosis mistakes symptoms for the core business leak:
- **BillPay is a working-capital financing franchise, not a MXN 9 transfer rail:** In Q2 2026, **99.4% of gross margin (`MXN 7.80M`)** came from our `1.5%` net credit spread (`2.0%` fee minus `0.5%` CoF). Net SPEI fees (`MXN 50.7K`) did not even cover Q2 support costs (`MXN 58.9K`). Mid-market accounts (`51+` employees) generate **71% of total contribution (`MXN 5.55M/Q`)**.
- **Half the alarm is measurement noise, and the month-5 cliff was self-inflicted:** **47.1% (`214`)** of flagged accounts did not churn (`94` paid within 60 days, `90` had no obligations due—bimonthly RCV/INFONAVIT, schools, project contractors—and `30` lost SAT/ERP sync). True mature churn is **26.7% (`240`)**, and `135` came from last year's 120-day 0% promo, which plunged **-27.2 pp** in month 5 (`83.6% → 56.4%`) vs. **-1.2 pp** organically, leaving **56.7% (`170/300`) unprofitable lifetime** (`MXN 3.99M` burned). Since Fintech A launched free SPEI in April, own-funds volume stayed flat (`Mar: 1,107 → Jun: 1,047`); Sales' exit survey (`11.1%` response, `5.9%` citing price) over-indexes on expiring promo SMBs.
- **The real leak is mid-market reconciliation friction:** Just **81 organic mid-market churned accounts** cost **MXN 3.86M/yr** (`75%` of real churn value). Once `>15%` of payments fail automatic invoice matching, churn jumps **5.5x** (`11.7% → 64.7%`; `100% ≥30%`). Bulk files omit mandatory UUIDs, our main own-funds rail delivers per-transfer detail a day late (`27.6%` unmatched), and multi-invoice payments fail `50%`. Today, **152 active accounts worth MXN 8.57M/yr** are losing `-5.0 to -7.6 pp` of payment share.

## 2. The Opportunity
- **Uncontested position in Mexico:** In SMBs (`1–50`), owners buy liquidity while external accountants often pay via bank portals (`17%` of market)—keep self-serve, zero subsidies. In Mid-Market (`51+`), Controllers buy credit and AP Analysts run weekly close. Banks (`52%`) and free-SPEI fintechs lack credit and SAT workflows; ERPs (`21%`) and payables software (`MXN 3,900/mo`) cannot move money or finance. **Only Clara unifies Credit + SPEI + Automated SAT Close + Corporate Card.**
- **Proven fix + Accountant wedge:** June's structured bulk-upload pilot (`32` accounts, `31` mid-market) cut unmatched rates to **1.3%** (`2.4%` on our primary own-funds rail) and halved support across **all** ERPs. In parallel, our **Accountant referral channel** delivers **half the churn of Direct Sales (`17.2%` vs. `36.2%`; `MXN 2.08M/Q`)**—clean UUID reconciliation turns accountants into a scalable growth channel.

## 3. The Bet, Sensitivity & Risk Mitigations (Q3–Q4 2026)
| Strategic Option | Eng (72, 36/Q) | Des (12) | CS (160h) | Ext (900K) | Imputed Cost | 12m Risk-Adj. Net Contrib.* | Payback | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **A. Automated Reconciliation (S1+S2)** | 24 | 4 | 60 | 180K | MXN 852K | **+MXN 1.03M** *(Base; +0.17M Cons.)* | **~6.3 mo** | **DO (Q3–Q4)** |
| **F. True Retention & Experiment** | 8 | 1 | 10 | 40K | MXN 264K | Enabler (fixes metric + A/B gate) | — | **DO (Q3)** |
| **C. Closed-Loop Collections Pilot** | 16 | 2 | 30 | 150K | MXN 598K | **-MXN 433K** *(pre-cannibalization)* | **>21 mo** | **DEFER 2027** |
| **B. Desktop ERP Integration** | 32 | 6 | 40 | 260K | MXN 1,156K | Only `41.7%` high-vol; 8–12w cert | — | **LEAVE OUT** |
| **D. Price Promo & Win-Back** | 8 | 2 | 40 | 240K | MXN 464K | Negative ROI repeat of 0% promo | — | **LEAVE OUT** |
| **E. Migrate Own-Funds Provider** | 14 | 1 | 30 | 120K | MXN 512K | Redundant + `+5.1K/yr` + re-sign | — | **LEAVE OUT** |

*\*Same Financial Measure (`[MODEL / ASSUMPTION]`): 12-Month Risk-Adjusted Incremental Contribution Net of Full Imputed Cost (`Eng-wks × MXN 28K + Ext Budget`). **Retention (A+F, MXN 1.116M cost):** Even at a **Conservative `15%` save** of `MXN 8.57M/yr` at-risk active contribution (`0%` win-back credit), net return is **`+MXN 0.17M` (`~10.4 mo` payback)**; at **Base `25%`**, **`+MXN 1.03M` (`~6.3 mo`)**. **Collections (C, MXN 598K cost):** Q2 exit `MXN 9M/mo × 0.3% = MXN 27K/mo` + ~`MXN 0.5K/mo` net SPEI = `MXN 330K/yr` max; at `50%` ramp/fee acceptance = `MXN 165K` gross → **`-MXN 433K` net (`>21 mo`)**, gated `6–10w` on Lending **plus a 5x cannibalization risk** if incoming collections pay suppliers before touching our `1.5%` credit line. Preserving `40` eng-weeks lets us redesign Collections in 2027 as credit auto-repayment.*

- **Blind Spots, Mitigations & Kill Triggers:**
  1. *Mandatory UUID upload drop-off* → **Mitigation:** 1-click deterministic candidate UUID suggestions (zero manual typing). **Trigger:** Mid-market unmatched stays `≥8%` at Week 6.
  2. *Data blind spots* (`30` SAT sync gaps, `10,423` unattributed receipts, `29.2%` without analytics consent) → **Mitigation:** Payment-level matching telemetry (`100%` coverage) + 1-click SAT reconnect + Option F A/B gate. **Trigger:** Zero lift in payment share/retention after Q3 despite `<5%` unmatched.
  3. *Competitor credit entry & untested `0.3%` fee* → **Mitigation:** Monthly competitive pricing watch + defer Collections until credit-safe redesign. **Trigger:** Rival launches invoice financing `≤1.5%`.
