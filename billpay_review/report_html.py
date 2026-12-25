"""Self-contained offline HTML Workbench aligned to Clara's brand identity.

Clara Brand System:
- Deep Navy:    #031E4D
- Primary Blue: #0853B6
- Accent Blue:  #AAC2FE
- Light Canvas: #F6F8FC / #FFFFFF

Zero external CDNs, zero JS frameworks — runs 100% offline in any browser.
"""

from __future__ import annotations

import html
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Dict, List, Optional


def _load_clara_logo_svg() -> str:
    """Load local white Clara SVG logo inline for 100% offline rendering."""
    logo_path = Path(__file__).resolve().parent.parent / "assets" / "clara-logo-white.svg"
    if logo_path.is_file():
        return logo_path.read_text(encoding="utf-8")
    return '<span style="font-size:20px;font-weight:800;letter-spacing:0.08em;color:#fff;">CLARA</span>'


def render_html_report(
    review_rows: List[Dict[str, str]],
    queue_rows: List[Dict[str, str]],
    output_path: Path,
    preflight_rows: Optional[List[Dict[str, str]]] = None,
    recovery_rows: Optional[List[Dict[str, str]]] = None,
    recovery_summary: Optional[Dict[str, object]] = None,
) -> None:
    """Render a Clara-branded, single-file offline HTML workbench."""
    preflight_rows = preflight_rows or []
    recovery_rows = recovery_rows or []
    recovery_summary = recovery_summary or {}

    state_counts = Counter(r["retention_state"] for r in review_rows)
    tier_counts = Counter(r["priority_tier"] for r in queue_rows)
    mature_total = sum(v for k, v in state_counts.items() if k != "IMMATURE")
    true_active_pct = (state_counts["ACTIVE"] / mature_total * 100) if mature_total else 0.0
    true_lapsed_pct = (state_counts["LAPSED"] / mature_total * 100) if mature_total else 0.0

    q2_contrib_total = sum((Decimal(r["contribution_3m_mxn"]) for r in review_rows), Decimal("0"))
    p1_risk_mxn = sum(
        (Decimal(r["risk_score_mxn"]) for r in queue_rows if r["priority_tier"] == "P1_AT_RISK_RECONCILIATION"),
        Decimal("0"),
    )

    before_pct = recovery_summary.get("unmatched_rate_before_pct", 0.0)
    after_pct = recovery_summary.get("unmatched_rate_after_pct", 0.0)
    rec_total = recovery_summary.get("recovered_total", 0)
    rec_s1 = recovery_summary.get("recovered_stage1_1to1", 0)
    rec_s2 = recovery_summary.get("recovered_stage2_bundle", 0)
    rec_part = recovery_summary.get("flagged_stage2_partial", 0)
    rec_exc = recovery_summary.get("remaining_exceptions", 0)
    rec_before_n = recovery_summary.get("q2_unmatched_before", 0)

    logo_svg = _load_clara_logo_svg()
    pf_json = json.dumps(preflight_rows, ensure_ascii=False)
    rec_json = json.dumps(recovery_rows[:250], ensure_ascii=False)
    queue_json = json.dumps(queue_rows[:350], ensure_ascii=False)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Clara BillPay Mexico — Reconciliation &amp; Retention Workbench</title>
<style>
  :root {{
    --clara-navy: #031E4D;
    --clara-blue: #0853B6;
    --clara-accent: #AAC2FE;
    --bg: #F6F8FC;
    --surface: #FFFFFF;
    --surface-soft: #EEF3FB;
    --border: #D9E2F1;
    --text: #0B1930;
    --muted: #526480;
    --green: #047857; --green-bg: #ECFDF5;
    --amber: #B45309; --amber-bg: #FFFBEB;
    --red: #B91C1C; --red-bg: #FEF2F2;
    --purple: #6D28D9; --purple-bg: #F5F3FF;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  header {{
    background: var(--clara-navy);
    color: #FFFFFF;
    padding: 18px 32px;
    border-bottom: 4px solid var(--clara-blue);
  }}
  .header-inner {{
    max-width: 1360px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    flex-wrap: wrap;
  }}
  .brand-group {{
    display: flex;
    align-items: center;
    gap: 18px;
  }}
  .clara-logo {{
    width: 118px;
    height: 22px;
    display: flex;
    align-items: center;
  }}
  .clara-logo svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .divider {{
    width: 1px;
    height: 26px;
    background: rgba(170, 194, 254, 0.35);
  }}
  header h1 {{
    margin: 0;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: #FFFFFF;
  }}
  .header-meta {{
    font-size: 12px;
    color: var(--clara-accent);
  }}
  .pill-tag {{
    background: rgba(8, 83, 182, 0.55);
    border: 1px solid rgba(170, 194, 254, 0.45);
    color: #FFFFFF;
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
  }}
  .container {{ max-width: 1360px; margin: 0 auto; padding: 24px 32px 64px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(235px, 1fr)); gap: 16px; margin-bottom: 20px; }}
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--clara-blue);
    border-radius: 10px;
    padding: 16px 18px;
    box-shadow: 0 2px 8px rgba(3, 30, 77, 0.04);
  }}
  .card.navy {{ border-top-color: var(--clara-navy); }}
  .card .label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 600; }}
  .card .val {{ font-size: 24px; font-weight: 700; margin: 6px 0 4px; color: var(--clara-navy); letter-spacing: -0.02em; }}
  .card .sub {{ font-size: 12px; color: var(--muted); }}
  .chips {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }}
  .chip {{
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 6px 11px;
    border-radius: 8px;
    font-size: 12px;
    color: var(--muted);
  }}
  .chip strong {{ color: var(--clara-navy); }}
  .tabs {{ display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 12px; }}
  .tab {{
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--clara-navy);
    padding: 9px 16px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.12s ease;
  }}
  .tab:hover {{ border-color: var(--clara-blue); background: var(--surface-soft); }}
  .tab.active {{ background: var(--clara-blue); color: #FFFFFF; border-color: var(--clara-blue); }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .controls {{ display: flex; gap: 10px; margin-bottom: 14px; flex-wrap: wrap; }}
  input, select {{
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 8px 12px;
    border-radius: 8px;
    font-size: 13px;
  }}
  input:focus, select:focus {{ outline: 2px solid var(--clara-accent); border-color: var(--clara-blue); }}
  .table-wrap {{
    overflow-x: auto;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--surface);
    box-shadow: 0 2px 8px rgba(3, 30, 77, 0.04);
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{
    background: var(--clara-navy);
    color: #FFFFFF;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  tr:hover td {{ background: var(--surface-soft); }}
  .badge {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap; }}
  .b-green {{ background: var(--green-bg); color: var(--green); border: 1px solid rgba(4,120,87,0.2); }}
  .b-amber {{ background: var(--amber-bg); color: var(--amber); border: 1px solid rgba(180,83,9,0.2); }}
  .b-red {{ background: var(--red-bg); color: var(--red); border: 1px solid rgba(185,28,28,0.2); }}
  .b-blue {{ background: var(--surface-soft); color: var(--clara-blue); border: 1px solid var(--clara-accent); }}
  .b-purple {{ background: var(--purple-bg); color: var(--purple); border: 1px solid rgba(109,40,217,0.2); }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }}
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="brand-group">
      <div class="clara-logo">{logo_svg}</div>
      <div class="divider"></div>
      <div>
        <h1>BillPay Mexico &mdash; Reconciliation &amp; Retention Workbench</h1>
        <div class="header-meta">100% Offline Deterministic Prototype (Python 3.9+ stdlib, zero LLM/ML) &bull; Annex 1 Cut: Mon 6 July 2026, 09:00 CDMX</div>
      </div>
    </div>
    <span class="pill-tag">2Q Bet: Option A (S1+S2) + Option F &bull; 32/72 Eng-Wks</span>
  </div>
</header>

<div class="container">
  <div class="kpis">
    <div class="card navy">
      <div class="label">True Mature Retention (Annex 1)</div>
      <div class="val">{true_active_pct:.1f}% ACTIVE</div>
      <div class="sub">{state_counts['LAPSED']} LAPSED ({true_lapsed_pct:.1f}%) &bull; {state_counts['NOT_DUE']} NOT_DUE &bull; {state_counts['INSUFFICIENT_DATA']} INSUFF</div>
    </div>
    <div class="card">
      <div class="label">Q2 Total Contribution</div>
      <div class="val">MXN {q2_contrib_total:,.0f}</div>
      <div class="sub">99.4% of gross margin from 1.5% net financing spread</div>
    </div>
    <div class="card">
      <div class="label">Next-Day Retry Recovery (Option A)</div>
      <div class="val">{before_pct:.2f}% &rarr; {after_pct:.2f}%</div>
      <div class="sub">Recovered {rec_total}/{rec_before_n} unmatched Q2 payments (S1: {rec_s1}, S2 Bundle: {rec_s2})</div>
    </div>
    <div class="card navy">
      <div class="label">P1 At-Risk Active Contribution</div>
      <div class="val">MXN {p1_risk_mxn:,.0f}/yr</div>
      <div class="sub">{tier_counts['P1_AT_RISK_RECONCILIATION']} ACTIVE accounts (&ge;15% unmatched or &ge;60m manual)</div>
    </div>
  </div>

  <div class="chips">
    <span class="chip">Total Companies: <strong>{len(review_rows)}</strong></span>
    <span class="chip">Mature (&gt;6m): <strong>{mature_total}</strong></span>
    <span class="chip">IMMATURE: <strong>{state_counts['IMMATURE']}</strong></span>
    <span class="chip">P2 Lapsed Recon Win-Back: <strong>{tier_counts['P2_LAPSED_RECON_WINBACK']}</strong></span>
    <span class="chip">P3 SAT/ERP Reconnect: <strong>{tier_counts['P3_SAT_SYNC_RECOVERY']}</strong></span>
  </div>

  <div class="tabs">
    <button class="tab active" onclick="showTab('preflight', this)">1. Pre-Flight Bulk File V2 Validator ({len(preflight_rows)})</button>
    <button class="tab" onclick="showTab('recovery', this)">2. Next-Day Reconciliation Retry ({len(recovery_rows)})</button>
    <button class="tab" onclick="showTab('queue', this)">3. Calibrated At-Risk Account Queue ({len(queue_rows)})</button>
  </div>

  <div id="tab-preflight" class="panel active">
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Row</th><th>Company</th><th>Supplier</th><th>Amount (MXN)</th>
            <th>Provided UUID(s)</th><th>Status</th><th>Code</th><th>Suggested UUID(s)</th><th>Coverage Alert</th><th>Message</th>
          </tr>
        </thead>
        <tbody id="pf-body"></tbody>
      </table>
    </div>
  </div>

  <div id="tab-recovery" class="panel">
    <div class="chips">
      <span class="chip">Stage 1 (1-to-1 Recovered): <strong>{rec_s1}</strong></span>
      <span class="chip">Stage 2 (Multi-Invoice Bundle): <strong>{rec_s2}</strong></span>
      <span class="chip">Stage 2 (Partial Flagged): <strong>{rec_part}</strong></span>
      <span class="chip">Exception Queue (Ambiguous/None): <strong>{rec_exc}</strong></span>
    </div>
    <div class="controls">
      <input id="rec-search" placeholder="Search payment_id / company_id..." oninput="renderRecovery()" />
      <select id="rec-filter" onchange="renderRecovery()">
        <option value="">All Retry Outcomes</option>
        <option value="RECOVERED_STAGE1_1TO1">RECOVERED_STAGE1_1TO1</option>
        <option value="RECOVERED_STAGE2_BUNDLE">RECOVERED_STAGE2_BUNDLE</option>
        <option value="FLAGGED_STAGE2_PARTIAL">FLAGGED_STAGE2_PARTIAL</option>
        <option value="EXCEPTION_AMBIGUOUS">EXCEPTION_AMBIGUOUS</option>
        <option value="EXCEPTION_NO_DETERMINISTIC_MATCH">EXCEPTION_NO_DETERMINISTIC_MATCH</option>
      </select>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Payment ID</th><th>Company</th><th>Created</th><th>Origin</th><th>Provider</th>
            <th>Amount</th><th>Before</th><th>Retry Outcome</th><th>Matched Obligation(s)</th><th>Reason</th>
          </tr>
        </thead>
        <tbody id="rec-body"></tbody>
      </table>
    </div>
  </div>

  <div id="tab-queue" class="panel">
    <div class="controls">
      <input id="q-search" placeholder="Search company_id / ERP..." oninput="renderQueue()" />
      <select id="q-tier" onchange="renderQueue()">
        <option value="">All Priority Tiers</option>
        <option value="P1_AT_RISK_RECONCILIATION">P1_AT_RISK_RECONCILIATION</option>
        <option value="P2_LAPSED_RECON_WINBACK">P2_LAPSED_RECON_WINBACK</option>
        <option value="P3_SAT_SYNC_RECOVERY">P3_SAT_SYNC_RECOVERY</option>
        <option value="P4_MONITOR_OR_NO_ACTION">P4_MONITOR_OR_NO_ACTION</option>
      </select>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Priority</th><th>Company</th><th>State</th><th>Size</th><th>ERP</th>
            <th>Q2 Contrib</th><th>Unmatched</th><th>Manual Mins</th><th>Annual Risk MXN</th><th>Action</th>
          </tr>
        </thead>
        <tbody id="q-body"></tbody>
      </table>
    </div>
  </div>
</div>

<script>
const PF = {pf_json};
const REC = {rec_json};
const QUEUE = {queue_json};

function esc(s) {{
  return String(s ?? '').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
}}
function badge(val) {{
  const v = String(val || '');
  let cls = 'b-blue';
  if (v.includes('READY') || v.includes('RECOVERED')) cls = 'b-green';
  else if (v.includes('WARN') || v.includes('NEEDS') || v.includes('FLAGGED') || v.includes('P2')) cls = 'b-amber';
  else if (v.includes('BLOCKED') || v.includes('AMBIGUOUS') || v.includes('EXCEPTION') || v.includes('P1')) cls = 'b-red';
  else if (v.includes('P3')) cls = 'b-purple';
  return `<span class="badge ${{cls}}">${{esc(v)}}</span>`;
}}
function showTab(name, btn) {{
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  btn.classList.add('active');
}}
function renderPreflight() {{
  document.getElementById('pf-body').innerHTML = PF.map(r => `<tr>
    <td>${{esc(r.row_number)}}</td><td class="mono">${{esc(r.company_id)}}</td><td class="mono">${{esc(r.supplier_id)}}</td>
    <td class="mono">${{esc(r.payment_amount_mxn)}}</td><td class="mono">${{esc(r.provided_obligation_ids)}}</td>
    <td>${{badge(r.validation_status)}}</td><td class="mono">${{esc(r.error_or_warning_code)}}</td>
    <td class="mono">${{esc(r.suggested_obligation_ids)}}</td><td class="mono">${{esc(r.coverage_alert)}}</td>
    <td>${{esc(r.message)}}</td></tr>`).join('');
}}
function renderRecovery() {{
  const q = document.getElementById('rec-search').value.toLowerCase();
  const f = document.getElementById('rec-filter').value;
  const rows = REC.filter(r => (!f || r.retry_outcome === f) && (!q || (r.payment_id + ' ' + r.company_id).toLowerCase().includes(q)));
  document.getElementById('rec-body').innerHTML = rows.map(r => `<tr>
    <td class="mono">${{esc(r.payment_id)}}</td><td class="mono">${{esc(r.company_id)}}</td>
    <td class="mono">${{esc(r.created_at)}}</td><td>${{esc(r.origin)}}</td><td>${{esc(r.provider)}}</td>
    <td class="mono">${{esc(r.amount_mxn)}}</td><td>${{esc(r.current_status)}}</td>
    <td>${{badge(r.retry_outcome)}}</td><td class="mono">${{esc(r.matched_obligation_ids)}}</td>
    <td>${{esc(r.reason)}}</td></tr>`).join('');
}}
function renderQueue() {{
  const q = document.getElementById('q-search').value.toLowerCase();
  const t = document.getElementById('q-tier').value;
  const rows = QUEUE.filter(r => (!t || r.priority_tier === t) && (!q || (r.company_id + ' ' + r.erp_type).toLowerCase().includes(q)));
  document.getElementById('q-body').innerHTML = rows.map(r => `<tr>
    <td>${{badge(r.priority_tier)}}</td><td class="mono">${{esc(r.company_id)}}</td><td>${{esc(r.retention_state)}}</td>
    <td>${{esc(r.employee_band)}}</td><td>${{esc(r.erp_type)}}</td><td class="mono">${{esc(r.contribution_3m_mxn)}}</td>
    <td class="mono">${{esc(r.not_auto_matched_share_3m)}}</td><td class="mono">${{esc(r.manual_matching_minutes)}}</td>
    <td class="mono">${{esc(r.risk_score_mxn)}}</td><td>${{esc(r.recommended_action)}}</td></tr>`).join('');
}}
renderPreflight(); renderRecovery(); renderQueue();
</script>
</body>
</html>"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(doc, encoding="utf-8")
