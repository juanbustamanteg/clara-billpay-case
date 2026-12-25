"""Build the 10-slide Clara BillPay Mexico Executive Review Deck.

Calibrated strictly to Senior PM craft standards (nicoladevera/pm-agent-kit):
- Narrative Arc: Situation -> Complication -> Resolution (Problem -> Opportunity -> Bet)
- Takeaway Headlines: Reading only the 10 headlines tells the entire strategic argument
- Visual Variety: Hero Number (Slide 2), Quote Pullout (Slide 5), 40/60 Split Text-Left/Visual-Right
  (Slide 7), Clean Charts (Slides 3, 4, 6), Same-Measure Sensitivity Table (Slide 8),
  Horizontal Timeline (Slide 9), Risk-Mitigation + Explicit Ask (Slide 10)
- Low Cognitive Load: Short scannable cues on slides; full talking track in PowerPoint Speaker Notes
- Brand Identity: Clara Deep Navy (#031E4D), Primary Blue (#0853B6), Accent (#AAC2FE), Official Logos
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
TOTAL_SLIDES = 10


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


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


def add_cues(slide, x, y, w, h, items, size=13.5, space_after=14):
    """Short, scannable executive cues (no dense multi-sentence paragraphs)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.04)
    for i, (lead, detail) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r1 = p.add_run()
        r1.text = "▸  " + lead
        r1.font.name = "Helvetica Neue"
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        if detail:
            p2 = tf.add_paragraph()
            p2.space_after = Pt(space_after)
            r2 = p2.add_run()
            r2.text = "    " + detail
            r2.font.name = "Helvetica Neue"
            r2.font.size = Pt(size - 1.5)
            r2.font.color.rgb = MUTED
    return tb


def add_header(slide, kicker, title, slide_num, footer_text):
    set_bg(slide, BG_LIGHT)
    add_box(slide, 0, 0, 13.333, 0.08, BLUE)
    if LOGO_NAVY.is_file():
        slide.shapes.add_picture(str(LOGO_NAVY), Inches(11.35), Inches(0.26), width=Inches(1.55))
    add_text(slide, 0.60, 0.22, 10.2, 0.26, kicker, size=10, bold=True, color=BLUE)
    add_text(slide, 0.60, 0.48, 10.5, 0.50, title, size=21, bold=True, color=NAVY)
    add_box(slide, 0.60, 1.06, 12.13, 0.02, ACCENT)
    add_text(slide, 0.60, 7.08, 11.1, 0.26, footer_text, size=9, color=MUTED)
    add_text(slide, 12.0, 7.08, 0.73, 0.26, f"{slide_num} / {TOTAL_SLIDES}", size=9, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


# ================= SLIDE 1: COVER =================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
add_box(s1, 0, 0, 0.22, 7.5, BLUE)
add_box(s1, 0.22, 0, 0.06, 7.5, ACCENT)
if LOGO_WHITE.is_file():
    s1.shapes.add_picture(str(LOGO_WHITE), Inches(0.85), Inches(0.85), width=Inches(2.45))
add_text(s1, 0.85, 2.05, 11.5, 0.36, "EXECUTIVE INVESTMENT REVIEW  •  PAYMENTS MEXICO", size=12, bold=True, color=ACCENT)
add_text(s1, 0.85, 2.50, 11.4, 1.35, "BillPay Mexico:\nTwo-Quarter Investment Bet", size=40, bold=True, color=WHITE)
add_text(
    s1, 0.85, 4.20, 10.2, 0.75,
    "Problem  →  Opportunity  →  Q3–Q4 Capital Allocation Recommendation",
    size=18, color=ACCENT
)
add_box(s1, 0.85, 5.45, 11.4, 0.02, BLUE)
add_text(s1, 0.85, 5.70, 11.4, 0.34, "Juan Bustamante  |  Product Lead Candidate, Payments Mexico", size=13, bold=True, color=WHITE)
add_text(s1, 0.85, 6.08, 11.4, 0.34, "Prepared for Clara Payments Leadership  •  July 6, 2026", size=11.5, color=ACCENT)
set_notes(s1, (
    "OPENING (20s): Today we are making one capital allocation call for Q3–Q4: "
    "do we revive last year's 0% financing promo, invest in Collections, or fix mid-market reconciliation? "
    "My recommendation is clear: approve 32 of 72 engineer-weeks for Automated Reconciliation (Option A) and "
    "True Retention Measurement (Option F), and freeze promo revival. Let me walk you through Problem -> Opportunity -> Bet."
))


# ================= SLIDE 2: HERO NUMBER — SITUATION =================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "01 / SITUATION  •  THE REAL BUSINESS MODEL", "99.4% of BillPay Gross Margin Comes From Financing, Not SPEI Fees", 2,
           "Source: Clara Q2 2026 P&L across 1,200 companies (MXN 7.79M total quarterly contribution)")

# Centered Hero Number
add_text(s2, 0.60, 1.55, 12.13, 1.45, "99.4%", size=88, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
add_text(s2, 1.50, 3.15, 10.33, 0.55, "MXN 7.80M of Q2 gross margin comes from our 1.5% net credit spread", size=20, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

# 3 clean contrast metrics row
metrics = [
    ("MXN 50.7K", "Net SPEI fee margin (0.6%)", BLUE),
    ("MXN 58.9K", "Q2 support cost (> SPEI margin)", RED_TXT),
    ("71%", "Q2 profit from Mid-Market (51+)", NAVY),
]
for i, (val, lbl, col) in enumerate(metrics):
    mx = 1.45 + i * 3.60
    add_rect(s2, mx, 4.25, 3.20, 1.55, WHITE, BORDER, 1)
    add_box(s2, mx, 4.25, 3.20, 0.08, col)
    add_text(s2, mx + 0.20, 4.50, 2.80, 0.55, val, size=28, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text(s2, mx + 0.20, 5.15, 2.80, 0.45, lbl, size=12, color=MUTED, align=PP_ALIGN.CENTER)

set_notes(s2, (
    "SPEAKER NOTES (45s): Before debating retention or pricing, we have to align on what business BillPay actually is. "
    "99.4% of Q2 gross margin — MXN 7.80M — comes from the 1.5% net financing spread (2% fee minus 0.5% cost of funds). "
    "The MXN 9 SPEI fee nets only MXN 50.7K across the entire quarter — less than our MXN 58.9K support cost. "
    "And 71% of total contribution comes from mid-market companies (51+ employees). "
    "SO WHAT? Every product decision must protect mid-market credit retention, not chase MXN 9 transfer volume."
))


# ================= SLIDE 3: COMPLICATION 1 — MEASUREMENT ILLUSION =================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "02 / THE PROBLEM  •  MEASUREMENT ILLUSION", "Nearly Half of the '50% Inactivity' Alarm Is Noise", 3,
           "Source: Annex 1 deterministic audit of 900 mature companies (>6 months tenure)")

add_rect(s3, 0.60, 1.30, 12.13, 4.65, WHITE, BORDER, 1)
s3.shapes.add_picture(str(CHARTS / "chart1_margin_and_churn_truth.png"), Inches(0.78), Inches(1.42), width=Inches(11.75))

add_rect(s3, 0.60, 6.12, 12.13, 0.72, SOFT_BLUE, ACCENT, 1)
add_text(s3, 0.85, 6.28, 11.6, 0.40,
         "True mature churn is 26.7% (240 accounts) — 214 flagged accounts are active, seasonal/not-due, or disconnected.",
         size=13.5, bold=True, color=NAVY)
set_notes(s3, (
    "SPEAKER NOTES (45s): The dashboard flags 454 of 900 mature companies (50.4%) as inactive because they had no payment in 30 days. "
    "When we apply true retention logic, 47.1% of that alarm vanishes: 94 paid within 60 days, 90 had nothing due "
    "(bimonthly RCV/INFONAVIT, schools, project contractors), and 30 lost SAT/ERP sync. "
    "SO WHAT? We cannot steer Q3–Q4 with a broken metric — Option F fixes this first."
))


# ================= SLIDE 4: COMPLICATION 2 — PROMO CLIFF VS FINTECH A =================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "03 / THE PROBLEM  •  DISPROVING THE DISCOUNT THESIS", "The Month-5 Drop Came From Our 0% Promo, Not Free-SPEI Rivals", 4,
           "Source: Cohort retention curves (dashboard_snapshot.csv) & monthly own-funds payment volume")

add_rect(s4, 0.60, 1.30, 12.13, 4.55, WHITE, BORDER, 1)
s4.shapes.add_picture(str(CHARTS / "chart2_promo_cliff_vs_organic.png"), Inches(0.88), Inches(1.40), width=Inches(11.55))

# 3 crisp metric pills underneath
pills = [
    ("56.7% Negative LTV", "170/300 promo cos unprofitable", RED_TXT),
    ("MXN 3.99M Burned", "MXN 0.79M CoF + 3.2M foregone", AMBER_TXT),
    ("0% Post-April Drop", "Own-funds flat after Fintech A", BLUE),
]
for i, (t1, t2, col) in enumerate(pills):
    px = 0.60 + i * 4.12
    add_rect(s4, px, 6.02, 3.88, 0.84, WHITE, BORDER, 1)
    add_box(s4, px, 6.02, 0.10, 0.84, col)
    add_text(s4, px + 0.22, 6.10, 3.55, 0.32, t1, size=13, bold=True, color=col)
    add_text(s4, px + 0.22, 6.44, 3.55, 0.30, t2, size=10.5, color=MUTED)

set_notes(s4, (
    "SPEAKER NOTES (50s): Look at the red line vs. the blue line. Organic cohorts hold flat at month 5 (-1.2 pp). "
    "The promo cohorts plunge -27.2 pp the exact day their 120-day 0% financing ends, leaving 57% unprofitable lifetime. "
    "Meanwhile, since Fintech A launched free SPEI in April, our own-funds volume stayed flat (Mar 1,107 -> Jun 1,047). "
    "Sales' exit survey (11% response rate) over-indexes on expiring promo SMBs. "
    "SO WHAT? Reviving FIN0_120 would destroy cash without fixing why profitable customers leave."
))


# ================= SLIDE 5: QUOTE / PULLOUT — VOICE OF THE CUSTOMER =================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5, NAVY)
add_box(s5, 0, 0, 13.333, 0.08, BLUE)
if LOGO_WHITE.is_file():
    s5.shapes.add_picture(str(LOGO_WHITE), Inches(11.35), Inches(0.28), width=Inches(1.55))
add_text(s5, 0.60, 0.26, 9.5, 0.28, "04 / THE PROBLEM  •  WHY PROFITABLE ACCOUNTS ACTUALLY LEAVE", size=10.5, bold=True, color=ACCENT)

add_text(
    s5, 1.15, 1.85, 11.0, 2.55,
    "“The financing worked for us.\nBut Clara’s payments didn’t link to invoices in our ERP and we had to capture them by hand.\nAt our volume, it’s impossible. It wasn’t price.”",
    size=29, bold=True, color=WHITE, align=PP_ALIGN.CENTER
)
add_box(s5, 5.65, 4.75, 2.0, 0.04, BLUE)
add_text(s5, 1.50, 5.00, 10.33, 0.45, "Controller  •  251+ Manufacturing Company (Churned — E02)", size=15, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
add_text(s5, 1.50, 5.55, 10.33, 0.45, "Echoed live today by active 251+ Food & Beverage AP Lead (E06) spending 91 min/close manually linking bulk files.", size=13, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s5, 12.0, 7.08, 0.73, 0.26, f"5 / {TOTAL_SLIDES}", size=9, bold=True, color=ACCENT, align=PP_ALIGN.RIGHT)
set_notes(s5, (
    "SPEAKER NOTES (35s): Let this quote sit for a second. This is a 251+ manufacturing controller — our exact high-margin ICP. "
    "They loved the credit line. They did not leave over MXN 9. They left because month-end close broke. "
    "And right now, CMP-10088 (E06) is following the exact same path: manual matching rose from 34 to 91 minutes and June financing dropped to zero. "
    "SO WHAT? Let's quantify how big this friction cliff is across the entire portfolio."
))


# ================= SLIDE 6: QUANTIFYING THE LEAK & PROVEN LEVERS =================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "05 / THE OPPORTUNITY  •  PROVEN LEVERS", "Churn Jumps 5.5x at ≥15% Unmatched — Putting MXN 8.57M/yr at Risk", 6,
           "Source: Organic mature churn analysis, June structured bulk-upload pilot (32 cos), & channel economics")

add_rect(s6, 0.60, 1.30, 12.13, 4.55, WHITE, BORDER, 1)
s6.shapes.add_picture(str(CHARTS / "chart3_recon_cliff_and_channel.png"), Inches(0.78), Inches(1.42), width=Inches(11.75))

pills6 = [
    ("MXN 8.57M/yr at Risk", "152 active accounts losing share now", RED_TXT),
    ("27.6% → 2.4% Proven", "June pilot cut unmatched & halved support", GREEN_TXT),
    ("17.2% Accountant Churn", "2.1x stickier than Direct Sales (MXN 2.08M/Q)", BLUE),
]
for i, (t1, t2, col) in enumerate(pills6):
    px = 0.60 + i * 4.12
    add_rect(s6, px, 6.02, 3.88, 0.84, WHITE, BORDER, 1)
    add_box(s6, px, 6.02, 0.10, 0.84, col)
    add_text(s6, px + 0.22, 6.10, 3.55, 0.32, t1, size=13, bold=True, color=col)
    add_text(s6, px + 0.22, 6.44, 3.55, 0.30, t2, size=10.5, color=MUTED)

set_notes(s6, (
    "SPEAKER NOTES (50s): Two powerful levers jump straight out of the data. "
    "First, once unmatched payments cross 15%, churn jumps 5.5x (11.7% to 64.7%). We already lost MXN 3.86M/yr across 81 organic mid-market accounts, "
    "and 152 active accounts worth MXN 8.57M/yr are in the danger zone today. June's pilot proved the fix works: unmatched dropped from 27.6% to 2.4%. "
    "Second, our Accountant referral channel has HALF the churn of Direct Sales (17.2% vs 36.2%) and generates MXN 2.08M/Q. "
    "Fixing close turns accountants into a scalable GTM moat."
))


# ================= SLIDE 7: 40/60 SPLIT (TEXT LEFT, VISUAL RIGHT) — MEXICO MOAT =================
s7 = prs.slides.add_slide(BLANK)
add_header(s7, "06 / THE OPPORTUNITY  •  MEXICO POSITIONING", "Only Clara Unifies Credit, SPEI, and Automated SAT Close in Mexico", 7,
           "2025 MX Finance Lead Survey (n=300): Price (41%), Effortless Reconciliation (39%), Paying Later (31%)")

# LEFT (40%): Clean strategic cues (Western reading order: Text LEFT!)
add_rect(s7, 0.60, 1.30, 4.85, 5.55, WHITE, BORDER, 1)
add_box(s7, 0.60, 1.30, 4.85, 0.08, NAVY)
add_text(s7, 0.84, 1.54, 4.35, 0.36, "Where We Play & How We Win", size=15.5, bold=True, color=NAVY)
add_cues(s7, 0.84, 2.08, 4.35, 4.55, [
    ("Mid-Market Core (51+ | 71% profit)", "Controller buys credit; AP Analyst runs weekly close."),
    ("Accountant Wedge (17.2% churn)", "Accountants control 17% of payments — make them champions."),
    ("SMBs (1–50 | Self-Serve Only)", "Owner wants liquidity; zero transfer-fee subsidies."),
    ("Defensible White Space", "Banks & Fintech A lack credit + SAT; ERPs cannot move money."),
], size=13, space_after=13)

# RIGHT (60%): 2x2 Competitive Matrix Visual
add_rect(s7, 5.68, 1.30, 7.05, 5.55, WHITE, BORDER, 1)
s7.shapes.add_picture(str(CHARTS / "chart4_competitive_2x2.png"), Inches(5.82), Inches(1.40), width=Inches(6.75))

set_notes(s7, (
    "SPEAKER NOTES (45s): In Mexico, finance leads rank transfer price (41%), effortless reconciliation (39%), and paying later (31%) almost equally. "
    "Look at the top-right quadrant: banks and Fintech A sit bottom-left (no credit, no SAT inbox); ERPs and Software B sit bottom-right (no money movement or financing). "
    "Only Clara sits in the top-right — IF we move from broken bulk reconciliation to automated close."
))


# ================= SLIDE 8: RESOLUTION — SAME-MEASURE CAPITAL ALLOCATION & SENSITIVITY =================
s8 = prs.slides.add_slide(BLANK)
add_header(s8, "07 / THE BET  •  SAME-MEASURE CAPITAL ALLOCATION", "Reconciliation Delivers Positive ROI Even Under Conservative Assumptions", 8,
           "[MODEL / ASSUMPTION] Same Measure: 12-Month Risk-Adjusted Net Contribution (Eng-wks x MXN 28K + Ext Budget)")

rows_data = [
    ["Option", "Eng (72)", "Imputed Cost", "12m Net Contrib.*", "Payback", "Decision"],
    ["A. Automated Reconciliation (S1+S2)", "24", "MXN 852K", "+MXN 1.03M (Base)", "~6.3 mo", "DO (Q3–Q4)"],
    ["F. True Retention & Experiment", "8", "MXN 264K", "Enabler (A/B gate)", "—", "DO (Q3)"],
    ["C. Closed-Loop Collections Pilot", "16", "MXN 598K", "-MXN 433K (pre-cannib.)", ">21 mo", "DEFER 2027"],
    ["B. Desktop ERP Integration", "32", "MXN 1,156K", "42% coverage; 8–12w cert", "—", "LEAVE OUT"],
    ["D. Price Promo & Win-Back", "8", "MXN 464K", "Negative LTV repeat", "—", "LEAVE OUT"],
    ["E. Migrate Own-Funds Provider", "14", "MXN 512K", "Redundant + re-sign risk", "—", "LEAVE OUT"],
]
tbl_shape = s8.shapes.add_table(len(rows_data), 6, Inches(0.60), Inches(1.30), Inches(12.13), Inches(3.35))
tbl = tbl_shape.table
col_w = [3.65, 1.15, 1.55, 2.78, 1.35, 1.65]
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
        run.font.size = Pt(11 if r_i == 0 else 10.5)
        run.font.bold = (r_i == 0 or c_i in (0, 5) or (r_i in (1, 3) and c_i == 3))
        if r_i == 0:
            run.font.color.rgb = WHITE
        elif r_i in (1, 2) and c_i in (3, 5):
            run.font.color.rgb = GREEN_TXT
        elif r_i == 3 and c_i in (3, 5):
            run.font.color.rgb = RED_TXT
        else:
            run.font.color.rgb = TEXT_DARK

# Two clean bottom cards: Sensitivity Range (no false precision!) + Collections 5x Cannibalization
add_rect(s8, 0.60, 4.90, 5.90, 1.95, GREEN_BG, BORDER, 1)
add_box(s8, 0.60, 4.90, 5.90, 0.07, GREEN_TXT)
add_text(s8, 0.82, 5.06, 5.45, 0.30, "Sensitivity Check — Option A + F (MXN 1.116M Cost)", size=12.5, bold=True, color=GREEN_TXT)
add_cues(s8, 0.82, 5.42, 5.45, 1.35, [
    ("Conservative (15% save)", "+MXN 0.17M net  •  ~10.4 mo payback (still positive)"),
    ("Base (25% save, 0% win-back)", "+MXN 1.03M net  •  ~6.3 mo payback"),
], size=11.5, space_after=6)

add_rect(s8, 6.83, 4.90, 5.90, 1.95, RED_BG, BORDER, 1)
add_box(s8, 6.83, 4.90, 5.90, 0.07, RED_TXT)
add_text(s8, 7.05, 5.06, 5.45, 0.30, "Why Collections (Option C) Waits Until 2027", size=12.5, bold=True, color=RED_TXT)
add_cues(s8, 7.05, 5.42, 5.45, 1.35, [
    ("5x Spread Cannibalization", "Collections paying suppliers before credit swaps 1.5% for 0.3%."),
    ("Lending Gate + Untested Fee", "Blocked 6–10 wks; MXN 27K/mo max at Q2 exit."),
], size=11.5, space_after=6)

set_notes(s8, (
    "SPEAKER NOTES (60s): To avoid false precision, look at the sensitivity on Option A+F: "
    "even if we only protect 15% of the MXN 8.57M/yr at-risk pool — with zero credit for winning back lapsed accounts — "
    "we are still net positive (+MXN 170K, ~10 month payback). At a realistic 25%, we deliver +MXN 1.03M net in 6.3 months. "
    "By contrast, Option C loses MXN 433K in year 1 on an untested 0.3% fee, waits 6–10 weeks on Lending, "
    "and risks cannibalizing our 1.5% credit spread by 5x. We defer it to 2027 to redesign it as credit auto-repayment."
))


# ================= SLIDE 9: HORIZONTAL TIMELINE + EXPLICIT ANTI-GOALS =================
s9 = prs.slides.add_slide(BLANK)
add_header(s9, "08 / THE BET  •  EXECUTION ROADMAP", "32 Eng-Weeks Fix Retention in Q3–Q4; 40 Weeks Stay Free for 2027", 9,
           "Capacity Fit: 20 eng-wks in Q3 + 12 eng-wks in Q4 (well under 36/Q cap)  •  40 eng-wks strategic buffer")

# Horizontal connecting line
add_box(s9, 1.50, 2.02, 10.3, 0.05, ACCENT)

nodes = [
    ("Q3 WKS 1–6", "Foundation", "16 wks (Opt F + A S1)", BLUE,
     "Ship 5-state dashboard, Pre-Flight UUID Validator & Next-Day Retry (9.3% → 0.15%)."),
    ("Q3 WKS 7–12", "A/B Proof", "4 wks (Controlled Gate)", NAVY,
     "Roll out to 50% of 152 at-risk accounts vs. control; reconnect 30 SAT syncs."),
    ("Q4 WKS 1–12", "Scale & Win-Back", "12 wks (Opt A Stage 2)", GREEN_TXT,
     "Multi-invoice & partial matching, Accountant export kit, win-back 81 lapsed accounts."),
    ("2027", "Expand Moat", "40 wks Buffer Unlocked", AMBER_TXT,
     "Redesign Collections as credit auto-repayment loop + scale Accountant GTM."),
]
for i, (when, ttl, cap, col, desc) in enumerate(nodes):
    nx = 0.60 + i * 3.10
    # Node circle
    circ = s9.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx + 1.15), Inches(1.80), Inches(0.48), Inches(0.48))
    circ.fill.solid()
    circ.fill.fore_color.rgb = col
    circ.line.color.rgb = WHITE
    circ.line.width = Pt(2.5)
    add_text(s9, nx, 1.38, 2.80, 0.30, when, size=10.5, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_rect(s9, nx, 2.50, 2.82, 2.95, WHITE, BORDER, 1)
    add_box(s9, nx, 2.50, 2.82, 0.07, col)
    add_text(s9, nx + 0.16, 2.68, 2.50, 0.34, ttl, size=15, bold=True, color=NAVY)
    add_text(s9, nx + 0.16, 3.04, 2.50, 0.28, cap, size=10, bold=True, color=col)
    add_text(s9, nx + 0.16, 3.42, 2.50, 1.85, desc, size=11.5, color=TEXT_DARK)

# Explicit "Not Doing" Anti-Goals strip (Shreyas Doshi / pm-agent-kit Criterion 12)
add_rect(s9, 0.60, 5.75, 12.13, 1.08, SOFT_BLUE, ACCENT, 1)
add_box(s9, 0.60, 5.75, 0.12, 1.08, NAVY)
add_text(s9, 0.88, 5.86, 11.6, 0.26, "EXPLICITLY NOT DOING IN Q3–Q4 (PROTECTING SQUAD FOCUS)", size=9.5, bold=True, color=BLUE)
add_text(s9, 0.88, 6.16, 11.6, 0.56,
         "No 0% financing promos  •  No Desktop ERP connector (8–12w vendor lock)  •  No Provider A→B migration  •  No Collections pilot until redesigned without credit cannibalization.",
         size=12.5, bold=True, color=NAVY)

set_notes(s9, (
    "SPEAKER NOTES (45s): Execution stays comfortably under our 36 eng-week quarterly cap — 20 weeks in Q3, 12 in Q4 — "
    "leaving 40 weeks of option value. Notice the explicit Not-Doing list at the bottom: "
    "making trade-offs visible protects the squad from inbound scope creep from Sales or ERPs."
))


# ================= SLIDE 10: RISKS + MITIGATIONS & THE DECISION ASK =================
s10 = prs.slides.add_slide(BLANK)
add_header(s10, "09 / GOVERNANCE & THE ASK", "Key Risks Are Mitigated Upfront — Approve 32 Eng-Weeks for Q3", 10,
           "Backed by working offline prototype (10/10 tests), full PRD (12 edge cases), & 5-step SPEI incident playbook")

# Risks Paired with Mitigations Table (pm-agent-kit Criterion 3!)
r_data = [
    ["Key Risk / Blind Spot", "Upfront Mitigation", "Hard Pivot / Kill Trigger"],
    ["Mandatory UUID adds bulk-upload friction", "1-click deterministic candidate UUID suggestion; never type 36-char folio", "Stage 1 fails to cut mid-market unmatched <8% in 6 wks"],
    ["Matching improves but retention doesn't lift", "Option F A/B rollout isolates causal lift in share & retention before Q4 scale", "Zero directional lift in Q3 A/B test despite <5% unmatched"],
    ["29% lack analytics consent; 30 SAT sync gaps", "Trigger risk on payment-level matching (100% coverage) + 1-click SAT reconnect", "Sync disconnect rate >5% of mature base"],
    ["Free-SPEI rival launches invoice credit", "Monitor competitor credit pricing monthly; preserve 40 eng-wks buffer", "Rival launches invoice financing <=1.5%"],
]
t10 = s10.shapes.add_table(len(r_data), 3, Inches(0.60), Inches(1.30), Inches(12.13), Inches(3.85)).table
for idx, w in enumerate([3.55, 4.78, 3.80]):
    t10.columns[idx].width = Inches(w)

for r_i, r_vals in enumerate(r_data):
    for c_i, val in enumerate(r_vals):
        cell = t10.cell(r_i, c_i)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r_i == 0 else (WHITE if r_i % 2 == 1 else BG_LIGHT)
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = val
        run.font.name = "Helvetica Neue"
        run.font.size = Pt(11 if r_i == 0 else 10.8)
        run.font.bold = (r_i == 0 or c_i == 0)
        run.font.color.rgb = WHITE if r_i == 0 else (NAVY if c_i == 0 else TEXT_DARK)

# Explicit Decision Ask banner
add_rect(s10, 0.60, 5.45, 12.13, 1.38, NAVY)
add_box(s10, 0.60, 5.45, 0.14, 1.38, BLUE)
add_text(s10, 0.92, 5.60, 11.5, 0.28, "DECISION ASK FOR LEADERSHIP TODAY", size=10, bold=True, color=ACCENT)
add_text(s10, 0.92, 5.92, 11.5, 0.78,
         "1) Approve 32/72 eng-weeks for Option A (S1+S2) + Option F.   2) Freeze 0% promo revival.\n3) Greenlight CS migration of top 30 at-risk mid-market accounts before July close & expand Accountant referrals.",
         size=13.5, bold=True, color=WHITE)

set_notes(s10, (
    "CLOSING ASK (30s): Every risk is paired with an upfront mitigation and a hard pivot trigger — "
    "from 1-click UUID suggestions so upload UX doesn't drop off, to an A/B gate before Q4 scale. "
    "My ask today is straightforward: approve 32 engineer-weeks for Option A and Option F, freeze 0% promo revival, "
    "and let CS start migrating our top 30 at-risk mid-market accounts before July month-end close. Happy to take questions."
))

prs.save(str(OUT_PPTX))
print(f"Saved 10-slide pm-agent-kit calibrated Exec Review Deck to {OUT_PPTX}")
