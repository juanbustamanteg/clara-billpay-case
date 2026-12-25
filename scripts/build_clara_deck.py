"""Build the 10-slide Clara BillPay Mexico Executive Deck — Minimalist Swiss/Editorial Design.

Design principles (zero AI-template clichés):
- Pure crisp white (#FFFFFF) canvas with generous whitespace (no gray backgrounds, no rounded-box wrappers)
- 90% Monochrome Ink (#0A1628) + Slate (#5A6B82) + White; 10% surgical Clara Blue (#0853B6) & Crimson (#B91C1C)
- Razor-sharp 0.5–1pt hairline rules instead of heavy borders or drop shadows
- Financial-Times / Economist borderless tables (horizontal rules only, zero vertical gridlines)
- Full PowerPoint Speaker Notes on every slide
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

INK = RGBColor(0x0A, 0x16, 0x28)
NAVY = RGBColor(0x03, 0x1E, 0x4D)
BLUE = RGBColor(0x08, 0x53, 0xB6)
SLATE = RGBColor(0x5A, 0x6B, 0x82)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
RULE = RGBColor(0xE2, 0xE8, 0xF0)
SOFT_BLUE = RGBColor(0xF0, 0xF6, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)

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


def add_line(slide, x, y, w, h=0.014, color=RULE):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def add_rect(slide, x, y, w, h, fill_color):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.fill.background()
    return shp


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False, color=INK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0.02)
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


def style_cell_borders(cell, top=None, bottom=None):
    """Apply minimalist horizontal-only borders (zero vertical gridlines)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        existing = tcPr.find(qn(f"a:{edge}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{edge}")
        spec = top if edge == "lnT" else (bottom if edge == "lnB" else None)
        if spec is None:
            noFill = OxmlElement("a:noFill")
            ln.append(noFill)
        else:
            width_pt, hex_col = spec
            ln.set("w", str(int(width_pt * 12700)))
            solidFill = OxmlElement("a:solidFill")
            srgbClr = OxmlElement("a:srgbClr")
            srgbClr.set("val", hex_col)
            solidFill.append(srgbClr)
            ln.append(solidFill)
        tcPr.append(ln)


def add_header(slide, kicker, title, slide_num, footer_text):
    set_bg(slide, WHITE)
    if LOGO_NAVY.is_file():
        slide.shapes.add_picture(str(LOGO_NAVY), Inches(11.45), Inches(0.38), width=Inches(1.28))
    add_text(slide, 0.65, 0.34, 9.8, 0.24, kicker.upper(), size=9.5, bold=True, color=BLUE)
    add_text(slide, 0.65, 0.60, 10.5, 0.48, title, size=22, bold=True, color=INK)
    add_line(slide, 0.65, 1.18, 12.03, 0.015, RULE)
    add_line(slide, 0.65, 6.96, 12.03, 0.010, RULE)
    add_text(slide, 0.65, 7.04, 10.8, 0.26, footer_text, size=8.8, color=SLATE)
    add_text(slide, 11.9, 7.04, 0.78, 0.26, f"{slide_num:02d} / {TOTAL_SLIDES:02d}", size=8.8, bold=True, color=INK, align=PP_ALIGN.RIGHT)


# ================= SLIDE 1: ARCHITECTURAL COVER =================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
if LOGO_WHITE.is_file():
    s1.shapes.add_picture(str(LOGO_WHITE), Inches(0.85), Inches(0.85), width=Inches(2.15))
add_line(s1, 0.85, 1.55, 11.6, 0.012, RGBColor(0x1E, 0x3A, 0x6E))
add_text(s1, 0.85, 2.20, 10.5, 0.32, "PAYMENTS MEXICO  ·  TWO-QUARTER INVESTMENT RECOMMENDATION", size=11, bold=True, color=RGBColor(0xAA, 0xC2, 0xFE))
add_text(s1, 0.85, 2.65, 11.2, 1.45, "BillPay Mexico:\nProblem, Opportunity & Q3–Q4 Bet", size=42, bold=True, color=WHITE)
add_text(s1, 0.85, 4.45, 9.5, 0.70, "Allocating 72 engineer-weeks to protect Clara's core working-capital franchise.", size=17, color=RGBColor(0xCB, 0xD5, 0xE1))
add_line(s1, 0.85, 5.95, 11.6, 0.012, RGBColor(0x1E, 0x3A, 0x6E))
add_text(s1, 0.85, 6.18, 7.5, 0.30, "Juan Bustamante  ·  Product Lead Candidate, Payments Mexico", size=12, bold=True, color=WHITE)
add_text(s1, 8.80, 6.18, 3.65, 0.30, "July 6, 2026", size=12, color=RGBColor(0xAA, 0xC2, 0xFE), align=PP_ALIGN.RIGHT)
set_notes(s1, "OPENING (20s): Today we make one capital allocation call for Q3–Q4: approve 32 of 72 eng-weeks for Automated Reconciliation (Option A) and True Retention Measurement (Option F), and reject reviving 0% promos.")


# ================= SLIDE 2: HERO NUMBER — SITUATION =================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "01 · Situation", "99.4% of BillPay Gross Margin Comes From Financing, Not SPEI Fees", 2,
           "Source: Clara Q2 2026 P&L across 1,200 companies (MXN 7.79M quarterly contribution)")

add_text(s2, 0.65, 1.70, 12.03, 1.45, "99.4%", size=92, bold=True, color=INK, align=PP_ALIGN.CENTER)
add_text(s2, 1.40, 3.30, 10.53, 0.50, "MXN 7.80M of Q2 gross margin comes from our 1.5% net credit spread", size=19, color=BLUE, align=PP_ALIGN.CENTER)

add_line(s2, 1.50, 4.35, 10.33, 0.015, RULE)
stats = [
    ("MXN 50.7K", "Net SPEI fee margin (0.6%)", BLUE),
    ("MXN 58.9K", "Q2 support cost — exceeds SPEI fees", CRIMSON),
    ("71%", "Q2 contribution from Mid-Market (51+)", INK),
]
for i, (v, l, c) in enumerate(stats):
    sx = 1.50 + i * 3.55
    add_text(s2, sx, 4.65, 3.25, 0.55, v, size=28, bold=True, color=c, align=PP_ALIGN.CENTER)
    add_text(s2, sx, 5.26, 3.25, 0.40, l, size=11.5, color=SLATE, align=PP_ALIGN.CENTER)
set_notes(s2, "SPEAKER NOTES (45s): BillPay is a working-capital credit business (99.4% of gross margin), not a MXN 9 SPEI rail. Net transfer fees (MXN 50.7K) don't even cover support (MXN 58.9K). 71% of profit comes from mid-market (51+).")


# ================= SLIDE 3: THE PROBLEM — MEASUREMENT ILLUSION =================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "02 · The Problem", "Nearly Half of the '50% Inactivity' Alarm Is Measurement Noise", 3,
           "Source: Deterministic Annex 1 audit of 900 mature companies (>6 months tenure)")

s3.shapes.add_picture(str(CHARTS / "chart1_margin_and_churn_truth.png"), Inches(0.65), Inches(1.48), width=Inches(12.03))
add_line(s3, 0.65, 5.95, 12.03, 0.012, RULE)
add_text(s3, 0.65, 6.12, 12.03, 0.55,
         "True mature churn is 26.7% (240 accounts) — 214 flagged companies are active (31–60d), seasonal/not-due, or disconnected from SAT/ERP.",
         size=13, bold=True, color=INK)
set_notes(s3, "SPEAKER NOTES (45s): 454 of 900 mature accounts are flagged 'inactive' by the 30-day dashboard, but 47.1% are false alarms. We cannot steer Q3–Q4 with a broken metric — Option F fixes this first.")


# ================= SLIDE 4: THE PROBLEM — PROMO CLIFF =================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "03 · The Problem", "The Month-5 Drop Came From Our 0% Promo, Not Free-SPEI Rivals", 4,
           "Source: Cohort retention curves (dashboard_snapshot.csv) & monthly own-funds payment volume")

s4.shapes.add_picture(str(CHARTS / "chart2_promo_cliff_vs_organic.png"), Inches(0.80), Inches(1.42), width=Inches(11.7))
add_line(s4, 0.65, 5.75, 12.03, 0.012, RULE)
notes4 = [
    ("56.7% Negative LTV", "170 of 300 promo accounts unprofitable lifetime", CRIMSON),
    ("MXN 3.99M Burned", "MXN 0.79M funding cost + MXN 3.2M foregone fees", INK),
    ("Zero Post-April Drop", "Own-funds volume flat after Fintech A (Mar 1,107 → Jun 1,047)", BLUE),
]
for i, (t1, t2, c) in enumerate(notes4):
    nx = 0.65 + i * 4.10
    add_text(s4, nx, 5.92, 3.85, 0.30, t1, size=13, bold=True, color=c)
    add_text(s4, nx, 6.26, 3.85, 0.42, t2, size=10.5, color=SLATE)
set_notes(s4, "SPEAKER NOTES (50s): Organic cohorts hold flat at month 5 (-1.2 pp). Promo cohorts plunge -27.2 pp the day 0% financing ends. Meanwhile, own-funds volume did not drop after Fintech A launched free SPEI in April.")


# ================= SLIDE 5: EDITORIAL QUOTE PULLOUT =================
s5 = prs.slides.add_slide(BLANK)
set_bg(s5, NAVY)
if LOGO_WHITE.is_file():
    s5.shapes.add_picture(str(LOGO_WHITE), Inches(11.45), Inches(0.38), width=Inches(1.28))
add_text(s5, 0.65, 0.34, 9.5, 0.26, "04 · THE PROBLEM  ·  VOICE OF THE CUSTOMER", size=9.5, bold=True, color=RGBColor(0xAA, 0xC2, 0xFE))

add_text(
    s5, 1.15, 1.95, 11.0, 2.50,
    "“The financing worked for us. But Clara’s payments didn’t link to invoices in our ERP and we had to capture them by hand. At our volume, it’s impossible. It wasn’t price.”",
    size=27, bold=False, color=WHITE, align=PP_ALIGN.LEFT
)
add_line(s5, 1.15, 4.78, 1.8, 0.025, BLUE)
add_text(s5, 1.15, 5.05, 10.5, 0.36, "Controller  ·  251+ Manufacturing Company (Churned)", size=14, bold=True, color=WHITE)
add_text(s5, 1.15, 5.45, 10.5, 0.42, "Echoed today by an active 251+ Food & Beverage AP Lead spending 91 minutes per month-end close manually linking bulk files.", size=12, color=RGBColor(0xAA, 0xC2, 0xFE))
add_text(s5, 11.9, 7.04, 0.78, 0.26, f"05 / {TOTAL_SLIDES:02d}", size=8.8, bold=True, color=RGBColor(0xAA, 0xC2, 0xFE), align=PP_ALIGN.RIGHT)
set_notes(s5, "SPEAKER NOTES (35s): Our exact high-margin ICP loved the credit line and left because month-end close broke. Right now, CMP-10088 is following the exact same path — manual matching escalated from 34 to 91 minutes and June financing dropped to zero.")


# ================= SLIDE 6: THE OPPORTUNITY — PROVEN LEVERS =================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "05 · The Opportunity", "Churn Jumps 5.5x at ≥15% Unmatched — Putting MXN 8.57M/yr at Risk", 6,
           "Source: Organic mature churn analysis, June structured bulk-upload pilot (32 cos), & channel economics")

s6.shapes.add_picture(str(CHARTS / "chart3_recon_cliff_and_channel.png"), Inches(0.65), Inches(1.45), width=Inches(12.03))
add_line(s6, 0.65, 5.75, 12.03, 0.012, RULE)
notes6 = [
    ("MXN 8.57M/yr at Risk Today", "152 active mid-market accounts losing −5 to −8 pp share", CRIMSON),
    ("27.6% → 2.4% Proven Fix", "June's bulk-upload pilot cut unmatched & halved support", BLUE),
    ("17.2% Accountant Churn", "2.1x stickier than Direct Sales (MXN 2.08M/Q)", INK),
]
for i, (t1, t2, c) in enumerate(notes6):
    nx = 0.65 + i * 4.10
    add_text(s6, nx, 5.92, 3.85, 0.30, t1, size=13, bold=True, color=c)
    add_text(s6, nx, 6.26, 3.85, 0.42, t2, size=10.5, color=SLATE)
set_notes(s6, "SPEAKER NOTES (50s): Two proven levers: fixing bulk reconciliation (June pilot cut unmatched 27.6% -> 2.4% and halved support) protects MXN 8.57M/yr; and scaling our Accountant channel (17.2% churn vs 36.2% Sales) unlocks sticky growth.")


# ================= SLIDE 7: 40/60 SPLIT — MEXICO POSITIONING =================
s7 = prs.slides.add_slide(BLANK)
add_header(s7, "06 · The Opportunity", "Only Clara Unifies Credit, SPEI, and Automated SAT Close in Mexico", 7,
           "2025 MX Finance Lead Survey (n=300): Price (41%), Effortless Reconciliation (39%), Paying Later (31%)")

# LEFT 40%: Clean editorial typographic list separated by hairlines (zero boxes)
segs = [
    ("Mid-Market Core (51+ · 71% of profit)", "Controller buys credit; AP Analyst runs weekly close. Automated matching locks in financing retention."),
    ("Accountant Channel (17.2% churn)", "Accountants control 17% of supplier payments. Clean UUID exports turn them into a scalable GTM wedge."),
    ("SMBs (1–50 · Self-Serve Only)", "Owner wants liquidity, not transfer discounts. Serve via self-serve credit with zero subsidies."),
    ("Uncontested White Space", "Banks & Fintech A lack credit + SAT inbox; ERPs & Software B (MXN 3.9K/mo) cannot move money or finance."),
]
for i, (h, b) in enumerate(segs):
    sy = 1.50 + i * 1.30
    add_text(s7, 0.65, sy, 4.65, 0.30, h, size=13, bold=True, color=INK)
    add_text(s7, 0.65, sy + 0.32, 4.65, 0.72, b, size=11, color=SLATE)
    if i < 3:
        add_line(s7, 0.65, sy + 1.14, 4.65, 0.010, RULE)

# RIGHT 60%: 2x2 Matrix directly on white canvas
s7.shapes.add_picture(str(CHARTS / "chart4_competitive_2x2.png"), Inches(5.75), Inches(1.42), width=Inches(6.90))
set_notes(s7, "SPEAKER NOTES (45s): Banks and Fintech A sit bottom-left; ERPs and Software B sit bottom-right. Only Clara owns the top-right white space — once bulk reconciliation works.")


# ================= SLIDE 8: SAME-MEASURE CAPITAL ALLOCATION (ECONOMIST TABLE) =================
s8 = prs.slides.add_slide(BLANK)
add_header(s8, "07 · The Bet", "Reconciliation Delivers Positive ROI Even in the Conservative Case", 8,
           "[MODEL / ASSUMPTION] Same Measure: 12-Month Risk-Adjusted Net Contribution (Eng-wks × MXN 28K + External Budget)")

rows8 = [
    ["Option", "Eng (72)", "Imputed Cost", "12m Net Contrib.*", "Payback", "Decision"],
    ["A. Automated Reconciliation (S1+S2)", "24", "MXN 852K", "+MXN 1.03M (Base)", "~6.3 mo", "DO · Q3–Q4"],
    ["F. True Retention & Experiment", "8", "MXN 264K", "Enabler (A/B gate)", "—", "DO · Q3"],
    ["C. Closed-Loop Collections Pilot", "16", "MXN 598K", "−MXN 433K (pre-cannib.)", ">21 mo", "DEFER 2027"],
    ["B. Desktop ERP Integration", "32", "MXN 1,156K", "42% coverage; 8–12w cert", "—", "LEAVE OUT"],
    ["D. Price Promo & Win-Back", "8", "MXN 464K", "Negative LTV repeat", "—", "LEAVE OUT"],
    ["E. Migrate Own-Funds Provider", "14", "MXN 512K", "Redundant + re-sign risk", "—", "LEAVE OUT"],
]
t8 = s8.shapes.add_table(len(rows8), 6, Inches(0.65), Inches(1.45), Inches(12.03), Inches(3.25)).table
for idx, w in enumerate([3.75, 1.05, 1.50, 2.83, 1.25, 1.65]):
    t8.columns[idx].width = Inches(w)

for r_i, r_vals in enumerate(rows8):
    for c_i, val in enumerate(r_vals):
        cell = t8.cell(r_i, c_i)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = SOFT_BLUE if r_i in (1, 2) else WHITE
        top_b = (1.5, "0A1628") if r_i == 0 else None
        bot_b = (1.2, "0A1628") if r_i in (0, len(rows8) - 1) else (0.5, "E2E8F0")
        style_cell_borders(cell, top=top_b, bottom=bot_b)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if c_i in (1, 2, 3, 4) else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = val
        run.font.name = "Helvetica Neue"
        run.font.size = Pt(10.5 if r_i == 0 else 10.5)
        run.font.bold = (r_i == 0 or c_i in (0, 5) or (r_i in (1, 3) and c_i == 3))
        if r_i in (1, 2) and c_i in (3, 5):
            run.font.color.rgb = BLUE
        elif r_i == 3 and c_i in (3, 5):
            run.font.color.rgb = CRIMSON
        elif r_i > 3 and c_i == 5:
            run.font.color.rgb = SLATE
        else:
            run.font.color.rgb = INK

# Clean editorial two-column bottom note (hairline only, zero pastel boxes)
add_line(s8, 0.65, 5.10, 5.75, 0.020, BLUE)
add_text(s8, 0.65, 5.24, 5.75, 0.28, "SENSITIVITY CHECK · OPTION A + F (MXN 1.116M COST)", size=9.5, bold=True, color=BLUE)
add_text(s8, 0.65, 5.56, 5.75, 1.15,
         "Conservative (15% save, 0% win-back): +MXN 0.17M net · ~10.4 mo payback.\nBase (25% save, 0% win-back): +MXN 1.03M net · ~6.3 mo payback.",
         size=11.5, color=INK)

add_line(s8, 6.93, 5.10, 5.75, 0.020, CRIMSON)
add_text(s8, 6.93, 5.24, 5.75, 0.28, "WHY COLLECTIONS (OPTION C) WAITS UNTIL 2027", size=9.5, bold=True, color=CRIMSON)
add_text(s8, 6.93, 5.56, 5.75, 1.15,
         "5x spread cannibalization: paying suppliers from collections before credit swaps 1.5% spread for an untested 0.3% fee, while waiting 6–10 wks on Lending.",
         size=11.5, color=INK)
set_notes(s8, "SPEAKER NOTES (60s): Even at a conservative 15% retention save with zero win-back credit, Option A+F is net positive (+MXN 170K). Collections loses MXN 433K and risks 5x credit cannibalization.")


# ================= SLIDE 9: MINIMALIST HORIZONTAL TIMELINE =================
s9 = prs.slides.add_slide(BLANK)
add_header(s9, "08 · Execution Roadmap", "32 Eng-Weeks Fix Retention in Q3–Q4; 40 Weeks Stay Free for 2027", 9,
           "Capacity: 20 eng-wks Q3 + 12 eng-wks Q4 (under 36/Q cap)  ·  40 eng-wks strategic buffer preserved")

add_line(s9, 0.65, 2.15, 12.03, 0.015, RULE)
nodes = [
    ("Q3 · WKS 1–6", "Foundation", "16 wks · Opt F + A S1", BLUE,
     "Ship 5-state dashboard, Pre-Flight UUID Validator & Next-Day Retry (cuts unmatched 9.3% → 0.15%)."),
    ("Q3 · WKS 7–12", "A/B Proof", "4 wks · Controlled Gate", INK,
     "Roll out to 50% of 152 at-risk accounts vs. control; reconnect 30 disconnected SAT syncs."),
    ("Q4 · WKS 1–12", "Scale & Win-Back", "12 wks · Opt A Stage 2", BLUE,
     "Ship multi-invoice & partial matching, Accountant export kit, and zero-discount win-back on 81 lapsed accounts."),
    ("2027 HORIZON", "Expand Moat", "40 wks Buffer", SLATE,
     "Redesign Collections as credit auto-repayment loop (zero cannibalization) + scale Accountant GTM."),
]
for i, (when, ttl, cap, col, desc) in enumerate(nodes):
    nx = 0.65 + i * 3.08
    dot = s9.shapes.add_shape(MSO_SHAPE.OVAL, Inches(nx), Inches(2.04), Inches(0.22), Inches(0.22))
    dot.fill.solid()
    dot.fill.fore_color.rgb = col
    dot.line.fill.background()
    add_text(s9, nx, 1.65, 2.75, 0.26, when, size=9.5, bold=True, color=col)
    add_text(s9, nx, 2.48, 2.75, 0.36, ttl, size=16, bold=True, color=INK)
    add_text(s9, nx, 2.86, 2.75, 0.26, cap, size=10, bold=True, color=col)
    add_text(s9, nx, 3.24, 2.75, 1.95, desc, size=11.5, color=SLATE)

add_line(s9, 0.65, 5.55, 12.03, 0.015, INK)
add_text(s9, 0.65, 5.72, 12.03, 0.24, "EXPLICITLY NOT DOING IN Q3–Q4 (PROTECTING FOCUS)", size=9.5, bold=True, color=SLATE)
add_text(s9, 0.65, 6.00, 12.03, 0.55,
         "No 0% financing promos   ·   No Desktop ERP connector (8–12w vendor lock)   ·   No Provider A→B migration   ·   No Collections pilot until credit-safe.",
         size=12.5, bold=True, color=INK)
set_notes(s9, "SPEAKER NOTES (45s): 20 eng-weeks in Q3, 12 in Q4, 40 preserved as option value. Explicit Not-Doing list protects the squad from scope creep.")


# ================= SLIDE 10: GOVERNANCE, MITIGATIONS & THE ASK =================
s10 = prs.slides.add_slide(BLANK)
add_header(s10, "09 · Governance & Decision Ask", "Key Risks Are Mitigated Upfront — Approve 32 Eng-Weeks for Q3", 10,
           "Backed by offline prototype (10/10 tests), full PRD (12 edge cases), & 5-step SPEI incident playbook")

r10 = [
    ["Key Risk / Blind Spot", "Upfront Mitigation", "Hard Pivot Trigger"],
    ["Mandatory UUID adds upload friction", "1-click deterministic candidate UUID suggestions (zero manual typing)", "Mid-market unmatched stays ≥8% at Wk 6"],
    ["Matching improves without retention lift", "Option F A/B rollout isolates causal lift before Q4 scale", "Zero lift in share/retention after Q3"],
    ["29% no analytics; 30 SAT sync gaps", "Payment-level matching telemetry (100% coverage) + 1-click SAT reconnect", "Sync disconnect rate >5% of mature base"],
    ["Free-SPEI rival launches invoice credit", "Monthly competitive credit watch + 40 eng-wks strategic buffer", "Rival launches invoice financing ≤1.5%"],
]
t10 = s10.shapes.add_table(len(r10), 3, Inches(0.65), Inches(1.45), Inches(12.03), Inches(3.45)).table
for idx, w in enumerate([3.55, 4.78, 3.70]):
    t10.columns[idx].width = Inches(w)

for r_i, r_vals in enumerate(r10):
    for c_i, val in enumerate(r_vals):
        cell = t10.cell(r_i, c_i)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = WHITE
        top_b = (1.5, "0A1628") if r_i == 0 else None
        bot_b = (1.2, "0A1628") if r_i in (0, len(r10) - 1) else (0.5, "E2E8F0")
        style_cell_borders(cell, top=top_b, bottom=bot_b)
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = val
        run.font.name = "Helvetica Neue"
        run.font.size = Pt(10.8)
        run.font.bold = (r_i == 0 or c_i == 0)
        run.font.color.rgb = INK if (r_i == 0 or c_i == 0) else SLATE

# Clean architectural Navy Ask bar at bottom
add_rect(s10, 0.65, 5.35, 12.03, 1.32, NAVY)
add_text(s10, 0.95, 5.52, 11.4, 0.24, "DECISION ASK FOR LEADERSHIP TODAY", size=9.5, bold=True, color=RGBColor(0xAA, 0xC2, 0xFE))
add_text(s10, 0.95, 5.82, 11.4, 0.72,
         "1) Approve 32/72 eng-weeks for Option A (S1+S2) + Option F.    2) Freeze 0% promo revival.\n3) Greenlight CS migration of top 30 at-risk mid-market accounts before July close & scale Accountant referrals.",
         size=13, bold=True, color=WHITE)
set_notes(s10, "CLOSING ASK (30s): Every risk is paired with an upfront mitigation and a hard pivot trigger. Ask: approve 32 eng-weeks, freeze promo revival, and greenlight CS migration of our top 30 at-risk accounts before July close.")

prs.save(str(OUT_PPTX))
print(f"Saved Minimalist Editorial Clara Deck to {OUT_PPTX}")
