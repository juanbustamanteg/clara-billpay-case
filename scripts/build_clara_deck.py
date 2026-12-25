"""Build a Captain-Led, Visual-First Executive Strategy Deck for Clara BillPay Mexico.

Zero walls of text. Real 2x Retina data charts + 2x2 Competitive Matrix + Visual Roadmap +
Monday-Morning Business Activations. Aligned 100% to Clara's official brand identity.
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = RGBColor(0x03, 0x1E, 0x4D)
BLUE = RGBColor(0x08, 0x53, 0xB6)
ACCENT = RGBColor(0xAA, 0xC2, 0xFE)
SOFT_BLUE = RGBColor(0xEE, 0xF3, 0xFB)
BG_LIGHT = RGBColor(0xF6, 0xF8, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_DARK = RGBColor(0x0B, 0x19, 0x30)
MUTED = RGBColor(0x52, 0x64, 0x80)
BORDER = RGBColor(0xD9, 0xE2, 0xF1)
GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)
GREEN_TXT = RGBColor(0x04, 0x78, 0x57)
RED_BG = RGBColor(0xFE, 0xF2, 0xF2)
RED_TXT = RGBColor(0xB9, 0x1C, 0x1C)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
AMBER_TXT = RGBColor(0xB4, 0x53, 0x09)

ROOT = Path("/Users/bernabebustamante/CLAUDE CODE Juan/CAREER/RECLUTAMIENTO/clara/05-casos-practicos")
ASSETS = ROOT / "clara-billpay-case" / "assets"
CHARTS = ASSETS / "charts"
LOGO_WHITE = ASSETS / "clara-logo-white.png"
LOGO_NAVY = ASSETS / "clara-logo-navy.png"
OUT_PPTX = ROOT / "2026-12-25-presentacion-billpay-mx.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = 0.03
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_box(slide, x, y, w, h, fill_color):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.fill.background()
    return shp


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False, color=TEXT_DARK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Helvetica Neue"
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=12.5, color=TEXT_DARK, space_after=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.04)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if ":" in item:
            lead, rest = item.split(":", 1)
            r1 = p.add_run()
            r1.text = "• " + lead + ":"
            r1.font.name = "Helvetica Neue"
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Helvetica Neue"
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = "Helvetica Neue"
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_header(slide, kicker, title, slide_num, footer_text):
    set_bg(slide, BG_LIGHT)
    add_box(slide, 0, 0, 13.333, 0.08, BLUE)
    if LOGO_NAVY.is_file():
        slide.shapes.add_picture(str(LOGO_NAVY), Inches(11.35), Inches(0.25), width=Inches(1.55))
    add_text(slide, 0.55, 0.20, 10.2, 0.26, kicker, size=10, bold=True, color=BLUE)
    add_text(slide, 0.55, 0.45, 10.6, 0.50, title, size=21.5, bold=True, color=NAVY)
    add_box(slide, 0.55, 1.03, 12.23, 0.02, ACCENT)
    add_text(slide, 0.55, 7.10, 11.2, 0.26, footer_text, size=9, color=MUTED)
    add_text(slide, 12.1, 7.10, 0.7, 0.26, f"{slide_num} / 9", size=9, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def add_activation_bar(slide, y, label, text, bg=SOFT_BLUE, accent=BLUE):
    add_rect(slide, 0.55, y, 12.23, 0.96, bg, ACCENT if bg == SOFT_BLUE else BORDER, 1)
    add_box(slide, 0.55, y, 0.12, 0.96, accent)
    add_text(slide, 0.82, y + 0.10, 11.75, 0.24, label.upper(), size=9.5, bold=True, color=accent)
    add_text(slide, 0.82, y + 0.36, 11.75, 0.52, text, size=12.5, bold=True, color=NAVY)


# ================= SLIDE 1: COVER =================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
add_box(s1, 0, 0, 0.22, 7.5, BLUE)
add_box(s1, 0.22, 0, 0.06, 7.5, ACCENT)
if LOGO_WHITE.is_file():
    s1.shapes.add_picture(str(LOGO_WHITE), Inches(0.85), Inches(0.85), width=Inches(2.45))
add_text(s1, 0.85, 2.05, 11.5, 0.36, "PAYMENTS MEXICO  •  TWO-QUARTER STRATEGIC MANDATE", size=12, bold=True, color=ACCENT)
add_text(s1, 0.85, 2.48, 11.4, 1.35, "BillPay Mexico:\nFrom Payments Rail to Financing Moat", size=38, bold=True, color=WHITE)
add_text(
    s1, 0.85, 4.18, 10.6, 0.82,
    "Where we are taking BillPay in Q3–Q4 2026, why we are stopping subsidies to fix mid-market reconciliation, and what every team activates Monday morning.",
    size=17, color=ACCENT
)
add_box(s1, 0.85, 5.38, 11.4, 0.02, BLUE)
add_text(s1, 0.85, 5.62, 11.4, 0.34, "Juan Bustamante  |  Product Lead, Payments Mexico", size=13, bold=True, color=WHITE)
add_text(s1, 0.85, 6.00, 11.4, 0.34, "Clara Leadership Strategy Review  •  July 6, 2026", size=11.5, color=ACCENT)


# ================= SLIDE 2: THE CAPTAIN'S MANDATE =================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "01 / THE CAPTAIN'S CALL", "Stop Fighting a MXN 9 Price War — Protect Our Credit Franchise", 2,
           "Strategic Mandate: Align Product, Sales, CS & Finance around BillPay's true profit engine")

pillars = [
    ("STOP", RED_TXT, RED_BG, "Zero-Margin Subsidies",
     "Kill the proposal to revive 0% financing promos. 57% of promo accounts were unprofitable and created the month-5 cliff."),
    ("FIX", BLUE, SOFT_BLUE, "Mid-Market Close Friction",
     "Invest 24 eng-wks in Automated Reconciliation (Option A S1+S2) to protect MXN 8.57M/yr of active accounts bleeding share."),
    ("ACTIVATE", GREEN_TXT, GREEN_BG, "True Metrics & Accountants",
     "Ship true 5-state retention + A/B rollout (Option F, 8 wks) and double down on our Accountant channel (half the churn: 17.2%)."),
    ("DEFER", AMBER_TXT, AMBER_BG, "Collections Until 2027",
     "Hold Collections (Option C) until redesigned — today it loses -MXN 433K net and risks cannibalizing our 1.5% spread by 5x."),
]
for i, (tag, col, bg, ttl, body) in enumerate(pillars):
    px = 0.55 + i * 3.12
    add_rect(s2, px, 1.32, 2.90, 3.65, WHITE, BORDER, 1)
    add_box(s2, px, 1.32, 2.90, 0.10, col)
    add_rect(s2, px + 0.18, 1.58, 1.15, 0.34, bg)
    add_text(s2, px + 0.18, 1.60, 1.15, 0.30, tag, size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text(s2, px + 0.18, 2.08, 2.54, 0.45, ttl, size=15, bold=True, color=NAVY)
    add_text(s2, px + 0.18, 2.60, 2.54, 2.15, body, size=12, color=TEXT_DARK)

add_activation_bar(
    s2, 5.30,
    "The Strategic Reframe That Unlocks Everything",
    "Clara has been pricing and measuring BillPay like a MXN 9 transfer rail, when 99.4% of gross margin is working-capital financing (MXN 31.2M/yr run-rate). Every Q3–Q4 decision protects and expands that financing engine — using only 32 of 72 engineer-weeks.",
    bg=SOFT_BLUE, accent=NAVY
)


# ================= SLIDE 3: IDENTITY MISMATCH (CHART 1) =================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "02 / THE BUSINESS REALITY", "99.4% of Profit Is Financing — And Half the Churn Alarm Is Noise", 3,
           "Source: Clara Q2 2026 P&L (1,200 companies) & Annex 1 deterministic retention audit")

add_rect(s3, 0.55, 1.22, 12.23, 4.55, WHITE, BORDER, 1)
s3.shapes.add_picture(str(CHARTS / "chart1_margin_and_churn_truth.png"), Inches(0.72), Inches(1.30), width=Inches(11.88))

add_activation_bar(
    s3, 5.94,
    "What This Activates in the Business Immediately",
    "1) Finance & Product retire the 30-day 'inactivity' KPI and adopt the 5-state retention view (Option F).  2) CS stops calling seasonal/not-due customers and targets the 30 disconnected SAT accounts for 1-click reconnection.",
    bg=SOFT_BLUE, accent=BLUE
)


# ================= SLIDE 4: KILLING THE SUBSIDY TRAP (CHART 2) =================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "03 / ENDING THE DISCOUNT DEBATE", "The Month-5 Cliff Was Self-Inflicted — Rivals Didn't Move Our Core", 4,
           "Source: Cohort retention curves (153 cohort-periods) & post-April 2026 own-funds volume tracking")

add_rect(s4, 0.55, 1.22, 12.23, 4.55, WHITE, BORDER, 1)
s4.shapes.add_picture(str(CHARTS / "chart2_promo_cliff_vs_organic.png"), Inches(0.85), Inches(1.30), width=Inches(11.6))

add_activation_bar(
    s4, 5.94,
    "What This Activates for Sales & Pricing",
    "Sales stops discounting financing for SMBs (57% negative LTV; MXN 3.99M burned) and pivots pitch to mid-market credit + effortless close. Own-funds volume stayed flat post-April (Mar 1,107 → Jun 1,047) — free-SPEI rivals are NOT eroding our core.",
    bg=AMBER_BG, accent=AMBER_TXT
)


# ================= SLIDE 5: TWO BUSINESS LEVERS (CHART 3) =================
s5 = prs.slides.add_slide(BLANK)
add_header(s5, "04 / WHERE WE ACTIVATE GROWTH & RETENTION", "Two Proven Levers: Fix the 5.5x Reconciliation Cliff & Scale Accountants", 5,
           "Source: Organic mature churn analysis, June structured bulk-upload pilot (32 cos), & channel retention economics")

add_rect(s5, 0.55, 1.22, 12.23, 4.55, WHITE, BORDER, 1)
s5.shapes.add_picture(str(CHARTS / "chart3_recon_cliff_and_channel.png"), Inches(0.72), Inches(1.32), width=Inches(11.88))

add_activation_bar(
    s5, 5.94,
    "What This Activates for Product, CS & GTM",
    "1) Product ships UUID bulk validation + next-day retry (June pilot cut unmatched 27.6% → 2.4% & halved support).  2) GTM scales the Accountant channel (17.2% churn, MXN 2.08M/Q) so accountants champion Clara.",
    bg=GREEN_BG, accent=GREEN_TXT
)


# ================= SLIDE 6: STRATEGIC MOAT IN MEXICO (CHART 4 + SEGMENT PLAYBOOK) =================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "05 / MEXICO MARKET STRATEGY & MOAT", "Clara Owns the Only Uncontested White Space in Mexico", 6,
           "2025 MX Finance Lead Survey (n=300): Price (41%), Effortless Reconciliation (39%), Paying Later (31%)")

add_rect(s6, 0.55, 1.24, 6.95, 5.65, WHITE, BORDER, 1)
s6.shapes.add_picture(str(CHARTS / "chart4_competitive_2x2.png"), Inches(0.68), Inches(1.36), width=Inches(6.68))

add_rect(s6, 7.72, 1.24, 5.06, 5.65, WHITE, BORDER, 1)
add_box(s6, 7.72, 1.24, 5.06, 0.08, NAVY)
add_text(s6, 7.95, 1.48, 4.6, 0.34, "Segment Playbook: How We Play to Win", size=15, bold=True, color=NAVY)
add_bullets(s6, 7.95, 1.94, 4.6, 4.75, [
    "Mid-Market Core (51+ | 71% of profit): Controller buys credit; AP Analyst runs weekly close. Win by eliminating manual invoice matching — locks in financing stickiness.",
    "Accountant Channel (17.2% churn | MXN 2.08M/Q): Accountants influence 17%+ of MX supplier payments (E01, E05). Give them clean UUID-linked exports so they become our growth engine.",
    "SMBs (1–50 | 29% of profit): Owner wants liquidity, not transfer discounts. Keep 100% self-serve; zero promo subsidies on own-funds transfers.",
    "Why Competitors Can't Copy Us: Banks & Fintech A lack credit + SAT inbox; ERPs & Software B (MXN 3.9K/mo) cannot move money or finance."
], size=12.2, space_after=11)


# ================= SLIDE 7: CAPITAL ALLOCATION & SAME-MEASURE COMPARISON =================
s7 = prs.slides.add_slide(BLANK)
add_header(s7, "06 / CAPITAL ALLOCATION & PORTFOLIO TRADE-OFFS", "Retention Beats Collections by MXN 1.46M — Without Credit Cannibalization", 7,
           "[MODEL / ASSUMPTION] Same Financial Measure: 12-Month Risk-Adjusted Incremental Contribution Net of Full Imputed Cost (Eng-wks x MXN 28K + Ext Budget)")

rows_data = [
    ["Strategic Option", "Eng (72)", "Imputed Cost", "12m Risk-Adj Net*", "Payback", "Captain's Rationale", "Decision"],
    ["A. Automated Reconciliation (S1+S2)", "24", "MXN 852K", "+MXN 1.03M (A+F)", "~6.3 mo", "Protects MXN 8.57M/yr active mid-market; pilot proven", "DO (Q3–Q4)"],
    ["F. True Retention & Experiment", "8", "MXN 264K", "Enabler", "—", "Fixes 47% false churn; gates scale with A/B proof", "DO (Q3)"],
    ["C. Closed-Loop Collections Pilot", "16", "MXN 598K", "-MXN 433K", ">21 mo", "Untested 0.3% fee, 6–10w Lending gate, 5x cannib. risk", "DEFER 2027"],
    ["B. Desktop ERP Integration", "32", "MXN 1,156K", "Narrow ROI", "—", "Only 42% of high-vol accounts; 8–12w vendor cert", "LEAVE OUT"],
    ["D. Price Promo & Win-Back", "8", "MXN 464K", "Negative ROI", "—", "Repeats unprofitable 0% promo (57% negative LTV)", "LEAVE OUT"],
    ["E. Migrate Own-Funds Provider", "14", "MXN 512K", "Redundant", "—", "Solved by Option A; +MXN 5.1K/yr + contract re-sign", "LEAVE OUT"],
]
tbl_shape = s7.shapes.add_table(len(rows_data), 7, Inches(0.55), Inches(1.26), Inches(12.23), Inches(3.45))
tbl = tbl_shape.table
col_w = [2.75, 0.90, 1.25, 1.65, 1.00, 3.53, 1.15]
for idx, w in enumerate(col_w):
    tbl.columns[idx].width = Inches(w)

for r_i, r_vals in enumerate(rows_data):
    for c_i, val in enumerate(r_vals):
        cell = tbl.cell(r_i, c_i)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        if r_i == 0:
            cell.fill.fore_color.rgb = NAVY
        elif r_i in (1, 2):
            cell.fill.fore_color.rgb = GREEN_BG
        elif r_i == 3:
            cell.fill.fore_color.rgb = RED_BG
        else:
            cell.fill.fore_color.rgb = WHITE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if c_i in (1, 2, 3, 4) else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = val
        run.font.name = "Helvetica Neue"
        run.font.size = Pt(10.5 if r_i == 0 else 10)
        run.font.bold = (r_i == 0 or c_i in (0, 6) or (r_i in (1, 3) and c_i == 3))
        if r_i == 0:
            run.font.color.rgb = WHITE
        elif r_i in (1, 2) and c_i in (3, 6):
            run.font.color.rgb = GREEN_TXT
        elif r_i == 3 and c_i in (3, 6):
            run.font.color.rgb = RED_TXT
        else:
            run.font.color.rgb = TEXT_DARK

add_activation_bar(
    s7, 4.96,
    "The Strategic Insight on Collections (Option C) — Why We Redesign Before Building",
    "Paying suppliers from incoming collections BEFORE credit swaps our 1.5% spread for an untested 0.3% fee (5x cannibalization). Preserving 40 eng-wks lets us redesign Collections in 2027 as a credit auto-repayment loop.",
    bg=RED_BG, accent=RED_TXT
)
add_text(s7, 0.60, 6.12, 12.1, 0.72,
         "Explicit Data Blind Spots Managed via Rollout: (1) True wallet share during 30 SAT sync gaps & unattributed receipts; (2) Manual matching hours for the 29% without analytics consent; (3) Willingness to pay future collection fees; (4) Future competitor credit launches.",
         size=10.5, italic=True, color=MUTED)


# ================= SLIDE 8: VISUAL STRATEGIC ROADMAP (Q3 -> Q4 -> 2027) =================
s8 = prs.slides.add_slide(BLANK)
add_header(s8, "07 / STRATEGIC ROADMAP & PRODUCT DIRECTION", "From Broken Close to Unbreakable Treasury Loop (Q3 2026 → 2027)", 8,
           "32 of 72 engineer-weeks committed (<=36/Q cap)  •  40 engineer-weeks preserved as strategic option value")

phases = [
    ("PHASE 1  •  Q3 WKS 1–6", BLUE, "Stop the Bleeding", "16 Eng-Wks (Opt F + Opt A S1)", [
        "Launch true 5-state retention dashboard (kill 30-day noise).",
        "Ship Pre-Flight Bulk Validator: enforce UUIDs, block double-payments & overpayments before SPEI.",
        "Deploy automated Next-Day Retry (proven to cut unmatched from 9.3% → 0.15%)."
    ]),
    ("PHASE 2  •  Q3 WKS 7–12", NAVY, "Prove Lift via A/B Gate", "4 Eng-Wks (Controlled Rollout)", [
        "Migrate 50% of the 152 at-risk mid-market accounts vs. control.",
        "Gate criteria: unmatched <4%, support -50%, directional lift in payment share.",
        "CS triggers 1-click SAT reconnection for 30 disconnected accounts."
    ]),
    ("PHASE 3  •  Q4 WKS 1–12", GREEN_TXT, "Scale & Win Back", "12 Eng-Wks (Opt A Stage 2)", [
        "Ship multi-invoice bundle & partial (PPD) matching.",
        "Migrate 100% of mid-market bulk payers & launch Accountant UUID export kit.",
        "Targeted CS win-back on 81 lapsed mid-market accounts (MXN 3.86M/yr pool — zero discounts)."
    ]),
    ("HORIZON 2  •  2027", AMBER_TXT, "Expand the Moat", "40 Eng-Wks Buffer Unlocked", [
        "Redesign Collections (Option C) as credit auto-repayment & working-capital expansion (zero cannibalization).",
        "Scale Accountant GTM channel (17.2% churn) as primary acquisition engine.",
        "Evaluate selective ERP integrations only if mid-market share stalls."
    ]),
]
for i, (ph, col, ttl, cap, pts) in enumerate(phases):
    px = 0.55 + i * 3.12
    add_rect(s8, px, 1.32, 2.90, 5.48, WHITE, BORDER, 1)
    add_box(s8, px, 1.32, 2.90, 0.10, col)
    add_text(s8, px + 0.16, 1.52, 2.58, 0.26, ph, size=9.2, bold=True, color=col)
    add_text(s8, px + 0.16, 1.78, 2.58, 0.36, ttl, size=14.5, bold=True, color=NAVY)
    add_rect(s8, px + 0.16, 2.18, 2.58, 0.32, SOFT_BLUE)
    add_text(s8, px + 0.22, 2.22, 2.46, 0.24, cap, size=9.2, bold=True, color=NAVY)
    add_bullets(s8, px + 0.16, 2.66, 2.58, 3.95, pts, size=11.3, space_after=9)


# ================= SLIDE 9: CAPTAIN'S ACCOUNTABILITY & MONDAY ACTIVATIONS =================
s9 = prs.slides.add_slide(BLANK)
add_header(s9, "08 / ACCOUNTABILITY & MONDAY-MORNING ACTIVATION", "What Every Team Activates Monday — And What Makes Me Pivot", 9,
           "Backed by working offline prototype (10/10 tests), full Senior PM PRD, & 5-step SPEI incident governance")

add_rect(s9, 0.55, 1.30, 6.20, 5.50, WHITE, BORDER, 1)
add_box(s9, 0.55, 1.30, 6.20, 0.08, BLUE)
add_text(s9, 0.80, 1.52, 5.7, 0.34, "Monday-Morning Business Activations", size=15, bold=True, color=NAVY)
add_bullets(s9, 0.80, 1.98, 5.7, 4.6, [
    "Product & Engineering: Kick off Option F dashboard + Option A Stage 1 (Pre-Flight UUID Validator + Next-Day Retry); lock deterministic ledger guardrails.",
    "Customer Success: Pull our prioritized list of 152 at-risk mid-market accounts (MXN 8.57M/yr) and migrate top 30 before July month-end close; reconnect 30 broken SAT syncs.",
    "Sales & Partnerships: Freeze promo revival; shift mid-market narrative to credit + effortless close; build referral motion with accounting firms (17.2% churn).",
    "Finance & Lending: Align on 1.5% financing spread as North Star margin; begin 2027 credit-policy design for non-cannibalizing Collections."
], size=12.4, space_after=11)

add_rect(s9, 7.00, 1.30, 5.78, 2.78, AMBER_BG, BORDER, 1)
add_box(s9, 7.00, 1.30, 5.78, 0.08, AMBER_TXT)
add_text(s9, 7.24, 1.50, 5.3, 0.32, "Hard Pivot / Kill Triggers (Accountability)", size=14, bold=True, color=NAVY)
add_bullets(s9, 7.24, 1.90, 5.3, 2.05, [
    "Efficacy Gate (Wk 6): Mid-market unmatched rate fails to drop below 8% → pause Stage 2 & audit upload UX.",
    "Retention Gate (End Q3): A/B test shows zero directional lift in payment share or retention despite <5% unmatched → reallocate Q4 capacity.",
    "Market Shift: Competitor launches invoice financing <=1.5% → trigger pricing defense."
], size=11.6, space_after=7)

add_rect(s9, 7.00, 4.26, 5.78, 2.54, WHITE, BORDER, 1)
add_box(s9, 7.00, 4.26, 5.78, 0.08, NAVY)
add_text(s9, 7.24, 4.46, 5.3, 0.32, "Operating Discipline & Risk Governance", size=14, bold=True, color=NAVY)
add_bullets(s9, 7.24, 4.86, 5.3, 1.80, [
    "Zero-Guessing Accounting: Ambiguous invoice ties always route to human confirmation — zero false ledger posts.",
    "Human Judgment Over Raw AI: Audited & discarded blind AI thresholds (30% → 15%) and caught Collections cannibalization.",
    "SPEI Incident Playbook: Circuit-break, Banxico CEP audit, strict idempotency, proactive client comms."
], size=11.6, space_after=7)

prs.save(str(OUT_PPTX))
print(f"Saved Captain-Led Visual Strategy Deck to {OUT_PPTX}")
