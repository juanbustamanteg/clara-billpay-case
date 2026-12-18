"""Zero-dependency offline interactive HTML report for the BillPay Action Queue.

Generates a single self-contained HTML file (no CDN, no network calls) that a PM
or CS Lead can open locally to inspect true retention states and act on P1–P3 queues.
"""

from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Dict, List

from .parser import parse_decimal


def render_html_report(
    review_rows: List[Dict[str, str]],
    queue_rows: List[Dict[str, str]],
    output_path: Path,
) -> None:
    """Write a self-contained offline HTML report to output_path."""
    state_counts = Counter(r["retention_state"] for r in review_rows)
    tier_counts = Counter(r["priority_tier"] for r in queue_rows)
    tier_risk = defaultdict(lambda: Decimal("0"))
    for r in queue_rows:
        tier_risk[r["priority_tier"]] += parse_decimal(r["risk_score_mxn"])

    total_companies = len(review_rows)
    mature_companies = total_companies - state_counts["IMMATURE"]
    q2_total_contrib = sum(
        (parse_decimal(r["contribution_3m_mxn"]) for r in review_rows), Decimal("0")
    )

    p1_n = tier_counts["P1_AT_RISK_RECONCILIATION"]
    p1_mxn = tier_risk["P1_AT_RISK_RECONCILIATION"]
    p2_n = tier_counts["P2_LAPSED_RECON_WINBACK"]
    p3_n = tier_counts["P3_SAT_SYNC_RECOVERY"]

    # Embed queue data safely for instant client-side filtering & search
    safe_json = json.dumps(queue_rows, ensure_ascii=False).replace("</", "<\\/")

    state_badges_html = "".join(
        f'<div class="chip"><strong>{html.escape(st)}</strong>: {state_counts[st]:,}</div>'
        for st in ("ACTIVE", "LAPSED", "NOT_DUE", "INSUFFICIENT_DATA", "IMMATURE")
    )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Clara BillPay Mexico — Retention &amp; Reconciliation Action Queue</title>
<style>
  :root {{
    --bg: #0f172a; --card: #1e293b; --border: #334155; --text: #f8fafc;
    --muted: #94a3b8; --accent: #38bdf8; --p1: #ef4444; --p2: #f59e0b;
    --p3: #8b5cf6; --p4: #22c55e;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: var(--bg); color: var(--text); padding: 24px; line-height: 1.45; }}
  h1 {{ margin: 0 0 6px; font-size: 22px; }}
  .sub {{ color: var(--muted); font-size: 13px; margin-bottom: 20px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin-bottom: 18px; }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
  .kpi-label {{ color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
  .kpi-val {{ font-size: 22px; font-weight: 700; margin-top: 4px; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
  .chip {{ background: var(--card); border: 1px solid var(--border); border-radius: 999px; padding: 6px 12px; font-size: 12px; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; align-items: center; }}
  input, select {{ background: var(--card); color: var(--text); border: 1px solid var(--border);
                   border-radius: 8px; padding: 8px 10px; font-size: 13px; }}
  .table-wrap {{ overflow-x: auto; background: var(--card); border: 1px solid var(--border); border-radius: 10px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }}
  th {{ color: var(--muted); font-weight: 600; position: sticky; top: 0; background: var(--card); }}
  td.action-col {{ white-space: normal; min-width: 240px; color: #cbd5e1; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }}
  .P1_AT_RISK_RECONCILIATION {{ background: rgba(239,68,68,.2); color: #fca5a5; }}
  .P2_LAPSED_RECON_WINBACK {{ background: rgba(245,158,11,.2); color: #fcd34d; }}
  .P3_SAT_SYNC_RECOVERY {{ background: rgba(139,92,246,.2); color: #c4b5fd; }}
  .P4_MONITOR_OR_NO_ACTION {{ background: rgba(34,197,94,.18); color: #86efac; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .footer {{ margin-top: 14px; color: var(--muted); font-size: 12px; }}
</style>
</head>
<body>
  <h1>Clara BillPay Mexico — Retention &amp; Reconciliation Action Queue</h1>
  <div class="sub">100% offline deterministic tool &middot; Cut: July 6, 2026 09:00 CDMX &middot; Powered by Annex 1 <code>company_review.csv</code></div>

  <div class="kpis">
    <div class="card"><div class="kpi-label">Total / Mature Companies</div><div class="kpi-val">{total_companies:,} / {mature_companies:,}</div></div>
    <div class="card"><div class="kpi-label">Q2 Total Contribution</div><div class="kpi-val">MXN {q2_total_contrib:,.2f}</div></div>
    <div class="card"><div class="kpi-label">P1 At-Risk (Reconciliation)</div><div class="kpi-val">{p1_n:,} (MXN {p1_mxn:,.0f}/yr)</div></div>
    <div class="card"><div class="kpi-label">P2 Lapsed Win-Back / P3 SAT</div><div class="kpi-val">{p2_n:,} / {p3_n:,}</div></div>
  </div>

  <div class="chips">{state_badges_html}</div>

  <div class="controls">
    <input id="search" type="search" placeholder="Search company_id, ERP, action..." />
    <select id="tierFilter">
      <option value="">All Priority Tiers</option>
      <option value="P1_AT_RISK_RECONCILIATION">P1 — At-Risk Reconciliation</option>
      <option value="P2_LAPSED_RECON_WINBACK">P2 — Lapsed Recon Win-Back</option>
      <option value="P3_SAT_SYNC_RECOVERY">P3 — SAT Sync Recovery</option>
      <option value="P4_MONITOR_OR_NO_ACTION">P4 — Monitor / No Action</option>
    </select>
    <select id="stateFilter">
      <option value="">All Retention States</option>
      <option value="ACTIVE">ACTIVE</option>
      <option value="LAPSED">LAPSED</option>
      <option value="NOT_DUE">NOT_DUE</option>
      <option value="INSUFFICIENT_DATA">INSUFFICIENT_DATA</option>
      <option value="IMMATURE">IMMATURE</option>
    </select>
    <span id="rowCount" style="color:var(--muted);font-size:12.5px;"></span>
  </div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Priority</th><th>Company</th><th>State</th><th>Size</th><th>ERP</th>
          <th class="num">Q2 Contrib (MXN)</th><th class="num">BillPay Share</th>
          <th class="num">Not Auto-Matched</th><th class="num">Q2 Bulk</th>
          <th class="num">Manual Min</th><th class="num">Risk / Opp (MXN)</th>
          <th>Recommended Action</th>
        </tr>
      </thead>
      <tbody id="tbody"></tbody>
    </table>
  </div>

  <div class="footer">
    Next roadmap extension (Option 2): Pre-payment Bulk CSV UUID Validator &amp; Next-Day Matcher Simulator.
  </div>

<script>
const ROWS = {safe_json};
const tbody = document.getElementById('tbody');
const searchEl = document.getElementById('search');
const tierEl = document.getElementById('tierFilter');
const stateEl = document.getElementById('stateFilter');
const countEl = document.getElementById('rowCount');

function esc(s) {{
  return String(s || '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
}}

function render() {{
  const q = searchEl.value.trim().toLowerCase();
  const tier = tierEl.value;
  const st = stateEl.value;
  const filtered = ROWS.filter(r => {{
    if (tier && r.priority_tier !== tier) return false;
    if (st && r.retention_state !== st) return false;
    if (q) {{
      const hay = (r.company_id + ' ' + r.erp_type + ' ' + r.employee_band + ' ' + r.recommended_action).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  countEl.textContent = `Showing ${{filtered.length}} of ${{ROWS.length}} companies`;
  tbody.innerHTML = filtered.slice(0, 300).map(r => `
    <tr>
      <td><span class="badge ${{esc(r.priority_tier)}}">${{esc(r.priority_tier)}}</span></td>
      <td><strong>${{esc(r.company_id)}}</strong></td>
      <td>${{esc(r.retention_state)}}</td>
      <td>${{esc(r.employee_band || '-')}}</td>
      <td>${{esc(r.erp_type || '-')}}</td>
      <td class="num">${{esc(r.contribution_3m_mxn)}}</td>
      <td class="num">${{esc(r.billpay_share_3m || '-')}}</td>
      <td class="num">${{esc(r.not_auto_matched_share_3m || '-')}}</td>
      <td class="num">${{esc(r.q2_bulk_payments)}}</td>
      <td class="num">${{esc(r.manual_matching_minutes)}}</td>
      <td class="num">${{esc(r.risk_score_mxn)}}</td>
      <td class="action-col">${{esc(r.recommended_action)}}</td>
    </tr>
  `).join('');
}}
searchEl.addEventListener('input', render);
tierEl.addEventListener('change', render);
stateEl.addEventListener('change', render);
render();
</script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(doc, encoding="utf-8")
