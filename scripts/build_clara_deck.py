"""Build a Senior/Lead PM Executive Strategy Deck for Clara BillPay Mexico.

Aligned 100% to Clara's official brand identity (#031E4D Deep Navy, #0853B6 Primary Blue,
#AAC2FE Accent Blue, #F6F8FC Light Canvas, official Clara SVG/PNG logos).
Written in executive Product Leadership language — zero code jargon, zero raw CSV schemas.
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


def add_bullets(slide, x, y, w, h, items, size=13, color=TEXT_DARK, space_after=10):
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
        slide.shapes.add_picture(str(LOGO_NAVY), Inches(11.35), Inches(0.26), width=Inches(1.55))
    add_text(slide, 0.55, 0.22, 10.2, 0.28, kicker, size=10, bold=True, color=BLUE)
    add_text(slide, 0.55, 0.48, 10.6, 0.52, title, size=22, bold=True, color=NAVY)
    add_box(slide, 0.55, 1.08, 12.23, 0.02, ACCENT)
    add_text(slide, 0.55, 7.08, 11.2, 0.28, footer_text, size=9.2, color=MUTED)
    add_text(slide, 12.1, 7.08, 0.7, 0.28, f"{slide_num} / 9", size=9.2, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, label, value, sub, accent=BLUE):
    add_rect(slide, x, y, w, h, WHITE, BORDER, 1)
    add_box(slide, x, y, w, 0.07, accent)
    add_text(slide, x + 0.18, y + 0.15, w - 0.36, 0.26, label.upper(), size=9, bold=True, color=MUTED)
    add_text(slide, x + 0.18, y + 0.42, w - 0.36, 0.48, value, size=24, bold=True, color=NAVY)
    add_text(slide, x + 0.18, y + 0.94, w - 0.36, 0.44, sub, size=10.5, color=MUTED)


# ================= SLIDE 1: EXECUTIVE COVER =================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
add_box(s1, 0, 0, 0.22, 7.5, BLUE)
add_box(s1, 0.22, 0, 0.06, 7.5, ACCENT)
if LOGO_WHITE.is_file():
    s1.shapes.add_picture(str(LOGO_WHITE), Inches(0.85), Inches(0.85), width=Inches(2.45))
add_text(s1, 0.85, 2.05, 11.5, 0.38, "PRODUCT STRATEGY REVIEW  •  PAYMENTS MEXICO", size=12, bold=True, color=ACCENT)
add_text(s1, 0.85, 2.48, 11.4, 1.35, "BillPay Mexico:\nTwo-Quarter Growth & Retention Strategy", size=38, bold=True, color=WHITE)
add_text(
    s1, 0.85, 4.18, 10.6, 0.8,
    "Protecting our core working-capital franchise, fixing mid-market reconciliation friction, and allocating Q3–Q4 squad capacity with financial discipline.",
    size=17, color=ACCENT
)
add_box(s1, 0.85, 5.38, 11.4, 0.02, BLUE)
add_text(s1, 0.85, 5.62, 11.4, 0.34, "Juan Bustamante  |  Product Lead Candidate, BillPay Mexico", size=13, bold=True, color=WHITE)
add_text(s1, 0.85, 6.00, 11.4, 0.34, "Prepared for Clara Payments Leadership  •  July 6, 2026", size=11.5, color=ACCENT)


# ================= SLIDE 2: EXECUTIVE DECISION (THE BET) =================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "01 / EXECUTIVE DECISION", "Protect High-Margin Financing — Do Not Subsidize Churn", 2,
           "Strategic Thesis: Clara BillPay Mexico Q3–Q4 2026 Investment Review")

add_kpi_card(s2, 0.55, 1.30, 2.9, 1.44, "Core Profit Engine", "99.4%", "of Q2 gross margin comes from working-capital financing", BLUE)
add_kpi_card(s2, 3.66, 1.30, 2.9, 1.44, "Real Mature Churn", "26.7%", "Nearly half of the 50% 'inactivity' alarm is noise", NAVY)
add_kpi_card(s2, 6.77, 1.30, 2.9, 1.44, "Active Value at Risk", "MXN 8.57M/yr", "152 mid-market accounts bleeding share from friction", RED_TXT)
add_kpi_card(s2, 9.88, 1.30, 2.9, 1.44, "Recommended Bet", "+MXN 1.03M", "Net 12m contrib. • 32/72 wks (~6.3m payback)", GREEN_TXT)

add_rect(s2, 0.55, 2.96, 12.23, 3.88, WHITE, BORDER, 1)
add_text(s2, 0.80, 3.16, 11.7, 0.34, "Three Strategic Decisions for Q3–Q4 2026", size=15, bold=True, color=NAVY)
add_bullets(s2, 0.80, 3.60, 11.7, 3.05, [
    "1. Say NO to reviving last year's 0% financing promo: It attracted subsidy-hunters (57% unprofitable lifetime) and created the artificial month-5 retention drop.",
    "2. Fix the real retention leak — Mid-Market month-end reconciliation: Mid-market accounts drive 71% of profit, yet churn jumps 5.5x when bulk payments fail to auto-match to invoices.",
    "3. Defer the Collections pilot until retention is secured: Collections delivers negative 12-month net contribution (-MXN 433K), depends on a 6–10 week Lending policy change, and risks cannibalizing our 1.5% credit spread with a 0.3% fee.",
    "4. Pair delivery with true retention measurement: Replace the misleading 30-day inactivity metric and gate rollout with a controlled experiment and hard pivot triggers."
], size=13.5, space_after=11)


# ================= SLIDE 3: BUSINESS MODEL & MEASUREMENT REALITY =================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "02 / BUSINESS DIAGNOSIS", "BillPay Is a Financing Franchise — And Half the Churn Alarm Is Illusion", 3,
           "Diagnosis based on 1,200 companies and Q2 2026 unit economics (MXN 7.79M quarterly contribution)")

add_rect(s3, 0.55, 1.32, 5.95, 5.48, WHITE, BORDER, 1)
add_box(s3, 0.55, 1.32, 5.95, 0.08, BLUE)
add_text(s3, 0.80, 1.55, 5.45, 0.36, "Where Value Actually Lives", size=15.5, bold=True, color=NAVY)
add_bullets(s3, 0.80, 2.04, 5.45, 4.5, [
    "Financing drives 99.4% of gross margin: MXN 7.80M/quarter from our 1.5% net credit spread (2.0% fee minus 0.5% cost of funds).",
    "SPEI fees are a break-even utility: Net transfer margin (MXN 50.7K/quarter) does not even cover Q2 support costs (MXN 58.9K).",
    "Mid-Market is the profit anchor: Companies with 51+ employees generate MXN 5.55M/quarter — 71% of total BillPay contribution.",
    "Strategic Implication: We win by making BillPay the effortless AP workflow for credit-using mid-market teams, not by fighting a MXN 9 price war."
], size=13.2, space_after=12)

add_rect(s3, 6.83, 1.32, 5.95, 5.48, WHITE, BORDER, 1)
add_box(s3, 6.83, 1.32, 5.95, 0.08, NAVY)
add_text(s3, 7.08, 1.55, 5.45, 0.36, "Why the 50% 'Inactivity' Chart Misleads Leadership", size=15.5, bold=True, color=NAVY)
add_bullets(s3, 7.08, 2.04, 5.45, 4.5, [
    "The false alarm: Calling any company without a 30-day payment 'inactive' flags 454 of 900 mature customers (50.4%).",
    "47% of flagged accounts did NOT churn: 94 paid recently (within 60 days), 90 had nothing due (bimonthly RCV/INFONAVIT, schools, project contractors), and 30 lost SAT/ERP sync.",
    "True churn is 26.7% (240 accounts): And more than half of those (135) were unprofitable promo cohorts leaving after day 120.",
    "The real business loss: Just 81 non-promo mid-market accounts represent MXN 3.86M/yr in lost contribution (75% of all real churn value)."
], size=13.2, space_after=12)


# ================= SLIDE 4: DISPROVING THE PRICE & PROMO MYTH =================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "03 / TESTING THE PRICING HYPOTHESIS", "Why Reviving Discounts Would Destroy Value — Not Save Customers", 4,
           "Evidence: Cohort retention curves, lifetime profitability, and post-April competitor impact")

add_rect(s4, 0.55, 1.32, 5.95, 5.48, WHITE, BORDER, 1)
add_box(s4, 0.55, 1.32, 5.95, 0.08, RED_TXT)
add_text(s4, 0.80, 1.55, 5.45, 0.36, "Last Year's 0% Promo Created the Month-5 Cliff", size=15, bold=True, color=NAVY)
add_bullets(s4, 0.80, 2.04, 5.45, 4.5, [
    "Post-promo collapse: Promo cohorts plunged -27.2 pp right after day 120 (84% to 56%), while organic cohorts held flat (-1.2 pp).",
    "Negative unit economics: 57% of promo customers (170 of 300) never turned profitable; lapsed promo accounts lost MXN 122K in direct contribution.",
    "High hidden cost: Financing MXN 158M at 0% cost MXN 0.79M in funding plus MXN 3.2M in foregone revenue.",
    "Lesson for Product & Sales: Subsidizing price attracts opportunistic SMBs who revert to their bank the moment normal pricing begins."
], size=13, space_after=12)

add_rect(s4, 6.83, 1.32, 5.95, 5.48, WHITE, BORDER, 1)
add_box(s4, 6.83, 1.32, 5.95, 0.08, BLUE)
add_text(s4, 7.08, 1.55, 5.45, 0.36, "Free-SPEI Competition Is Not Eroding Our Core", size=15, bold=True, color=NAVY)
add_bullets(s4, 7.08, 2.04, 5.45, 4.5, [
    "Flat volume post-launch: Since Fintech A introduced free SPEI in April 2026, own-funds payment volume stayed completely stable across both SMBs and Mid-Market.",
    "Exit survey distortion: Only 11% of surveyed accounts responded, heavily skewed toward SMBs whose promo had just expired — not our profitable mid-market base.",
    "Why competitors cannot copy us yet: Free-SPEI fintechs lack both working-capital credit lines and SAT invoice workflows.",
    "Strategic guardrail: We monitor competitor credit launches closely, but today's threat is internal friction, not external pricing."
], size=13, space_after=12)


# ================= SLIDE 5: CUSTOMER PAIN & OPERATIONAL ROOT CAUSE =================
s5 = prs.slides.add_slide(BLANK)
add_header(s5, "04 / CUSTOMER PAIN & ROOT CAUSE", "Reconciliation Friction Drives a 5.5x Churn Cliff in Mid-Market", 5,
           "Voice of the customer combined with June's structured bulk-upload pilot results")

# Voice of customer banner
add_rect(s5, 0.55, 1.28, 5.95, 1.32, SOFT_BLUE, ACCENT, 1)
add_text(s5, 0.78, 1.38, 5.5, 0.28, "CONTROLLER — 251+ MANUFACTURING (CHURNED)", size=9.5, bold=True, color=BLUE)
add_text(s5, 0.78, 1.66, 5.5, 0.85, "\"The financing worked for us. But Clara's payments didn't link to invoices in our ERP and we had to capture them by hand. At our volume, it's impossible. It wasn't price.\"", size=11.5, italic=True, color=NAVY)

add_rect(s5, 6.83, 1.28, 5.95, 1.32, AMBER_BG, BORDER, 1)
add_text(s5, 7.06, 1.38, 5.5, 0.28, "AP LEAD — 251+ FOOD & BEVERAGE (AT RISK TODAY)", size=9.5, bold=True, color=AMBER_TXT)
add_text(s5, 7.06, 1.66, 5.5, 0.85, "\"Month-end close got harder this quarter. We put more payments in each bulk file and end up linking invoices by hand. If this continues, we'll review with the director.\"", size=11.5, italic=True, color=NAVY)

add_rect(s5, 0.55, 2.82, 12.23, 4.02, WHITE, BORDER, 1)
add_text(s5, 0.80, 3.00, 11.7, 0.34, "How Operational Friction Turns Profitable Accounts Into Silent Churn", size=14.5, bold=True, color=NAVY)
add_bullets(s5, 0.80, 3.44, 11.7, 3.2, [
    "The breaking point: Once more than 15% of a company's payments fail automatic invoice matching, churn jumps from 11.7% to 64.7% (5.5x) — and reaches 100% above 30%.",
    "Why it happens: Bulk payment uploads don't require an invoice UUID, our primary own-funds rail sends per-transfer detail a day late (after our matcher stops trying), and multi-invoice payments fail half the time.",
    "Proof the fix works: In June's pilot with 32 customers (31 mid-market), structured bulk uploads slashed unmatched rates from 27.6% to 2.4% on our main own-funds rail and cut support contacts in half.",
    "Urgency right now: 152 active accounts worth MXN 8.57M/year are already inside the danger zone and losing 5 to 8 percentage points of payment share quarter-over-quarter."
], size=13, space_after=10)


# ================= SLIDE 6: MARKET POSITIONING IN MEXICO =================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "05 / MARKET & ICP POSITIONING IN MEXICO", "Who Buys, Who Uses, and Why Clara Wins Over Banks & ERPs", 6,
           "2025 Survey of 300 Mexican Finance Leads: Top buying criteria are Price (41%), Effortless Reconciliation (39%), and Paying Later (31%)")

cards = [
    ("SMBs (1–50 Employees)", BLUE, [
        "Decision Maker: Business owner focused primarily on cash flow and paying later.",
        "Daily Operator: Often an external accounting firm paying via bank portal (17% of market).",
        "Economics: 29% of Q2 contribution; high price sensitivity when not using credit.",
        "Strategy: Serve via self-serve & credit; do not subsidize own-funds transfers."
    ]),
    ("Mid-Market (51+ Employees)", NAVY, [
        "Decision Maker: Finance Director or Controller (71% of BillPay's Q2 contribution).",
        "Daily Operator: Accounts Payable analyst managing weekly batches and intense month-end close.",
        "Adoption Trigger: Needs working capital without breaking ERP audit trails.",
        "Strategy: Our core ICP — winning month-end close locks in financing retention."
    ]),
    ("Clara's Defensible Moat", GREEN_TXT, [
        "Business Banks (52%): Cheap SPEI, but zero invoice matching and no instant invoice financing.",
        "ERPs (21%) & Payables Software (MXN 3.9K/mo): Strong reconciliation, but cannot move money or finance.",
        "Free-SPEI Fintechs: Cheap transfers + card, but no invoice inbox and no credit line.",
        "Why Clara Wins: Only unified Credit + SPEI + SAT Reconciliation + Corporate Card — when matching works."
    ]),
]
for i, (hdr, acc, pts) in enumerate(cards):
    cx = 0.55 + i * 4.18
    add_rect(s6, cx, 1.32, 3.92, 5.48, WHITE, BORDER, 1)
    add_box(s6, cx, 1.32, 3.92, 0.08, acc)
    add_text(s6, cx + 0.22, 1.55, 3.48, 0.36, hdr, size=14.5, bold=True, color=NAVY)
    add_bullets(s6, cx + 0.22, 2.04, 3.48, 4.5, pts, size=12.5, space_after=11)


# ================= SLIDE 7: PORTFOLIO TRADE-OFFS & SAME-MEASURE COMPARISON =================
s7 = prs.slides.add_slide(BLANK)
add_header(s7, "06 / TWO-QUARTER PORTFOLIO & FINANCIAL DISCIPLINE", "Same-Measure Comparison: Retention Beats Collections by MXN 1.46M", 7,
           "[MODEL / ASSUMPTION] Same Financial Measure: 12-Month Risk-Adjusted Incremental Contribution Net of Full Imputed Cost (Eng-wks x MXN 28K + Ext Budget)")

rows_data = [
    ["Investment Option", "Eng-Wks (72)", "Imputed Cost", "12m Risk-Adj Net*", "Payback", "Strategic Rationale", "Decision"],
    ["A. Automated Reconciliation (S1+S2)", "24", "MXN 852K", "+MXN 1.03M (A+F)", "~6.3 mo", "Protects MXN 8.57M/yr active mid-market; proven pilot", "DO (Q3–Q4)"],
    ["F. True Retention & Experiment", "8", "MXN 264K", "Enabler", "—", "Eliminates 47% false churn; gates rollout with A/B proof", "DO (Q3)"],
    ["C. Closed-Loop Collections Pilot", "16", "MXN 598K", "-MXN 433K", ">21 mo", "Untested 0.3% fee, 6–10w Lending gate, 5x cannib. risk", "DEFER"],
    ["B. Desktop ERP Integration", "32", "MXN 1,156K", "Narrow ROI", "—", "Covers only 42% of high-vol accounts; 8–12w vendor cert", "LEAVE OUT"],
    ["D. Price Promo & Win-Back", "8", "MXN 464K", "Negative ROI", "—", "Repeats unprofitable 0% promo (57% negative LTV)", "LEAVE OUT"],
    ["E. Migrate Own-Funds Provider", "14", "MXN 512K", "Redundant", "—", "Solved by Option A; adds +MXN 0.50/tx + contract re-sign", "LEAVE OUT"],
]
tbl_shape = s7.shapes.add_table(len(rows_data), 7, Inches(0.55), Inches(1.30), Inches(12.23), Inches(3.45))
tbl = tbl_shape.table
col_w = [2.75, 1.10, 1.25, 1.65, 1.00, 3.33, 1.15]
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

add_rect(s7, 0.55, 4.95, 12.23, 1.92, WHITE, BORDER, 1)
add_box(s7, 0.55, 4.95, 12.23, 0.06, RED_TXT)
add_text(s7, 0.80, 5.10, 11.7, 0.30, "Why Collections (Option C) Is a Strategic Trap Right Now — Even Before Lending Delays", size=13, bold=True, color=NAVY)
add_bullets(s7, 0.80, 5.44, 11.7, 1.35, [
    "5x Margin Cannibalization Risk: Using incoming customer collections to pay suppliers BEFORE touching the credit line replaces our 1.5% net financing spread with an untested 0.3% collection fee.",
    "Small Near-Term Scale: At Q2 exit, 25 pilot companies generate at most MXN 27K/month in collection fees (MXN 330K/yr max run-rate), vs. MXN 2.14M/yr conservatively protected by retaining just 25% of at-risk mid-market accounts."
], size=12, space_after=6)


# ================= SLIDE 8: PRODUCT VISION & CUSTOMER EXPERIENCE =================
s8 = prs.slides.add_slide(BLANK)
add_header(s8, "07 / PRODUCT SOLUTION & CUSTOMER JOURNEY", "Zero-Friction Month-End Close: End-to-End Automated Reconciliation", 8,
           "Backed by full Senior PM PRD, Happy Path flow, 12 Edge Cases, and a live working offline prototype")

steps = [
    ("01  PRE-FLIGHT CHECK", BLUE, "Validate Before Money Moves", [
        "Guides AP analysts to link CFDI invoices before SPEI dispatch.",
        "Blocks double-payments, batch duplicates & overpayments upfront.",
        "Suggests exact unpaid invoice matches with 1-click confirmation."
    ]),
    ("02  SMART EXECUTION", NAVY, "Multi-Invoice & Partial Ready", [
        "Supports 1 bulk payment covering multiple supplier invoices.",
        "Handles partial installment payments (PPD) cleanly.",
        "Flags SAT/ERP sync gaps proactively so invoices aren't missed."
    ]),
    ("03  NEXT-DAY RETRY", BLUE, "Automatic Post-Settlement Link", [
        "Re-runs deterministic matching automatically when bank detail arrives next day.",
        "Never guesses on ambiguous ties — protects accounting integrity.",
        "Proven in simulation to cut unmatched rates from 9.3% to 0.15%."
    ]),
    ("04  PROACTIVE CS", GREEN_TXT, "Close the Loop Before Churn", [
        "Surfaces the 152 high-value accounts crossing the 15% friction cliff.",
        "Arms Customer Success to migrate accounts before month-end close.",
        "Tracks true retention lift via controlled rollout (Option F)."
    ]),
]
for i, (tag, acc, ttl, pts) in enumerate(steps):
    sx = 0.55 + i * 3.12
    add_rect(s8, sx, 1.40, 2.90, 4.35, WHITE, BORDER, 1)
    add_box(s8, sx, 1.40, 2.90, 0.08, acc)
    add_text(s8, sx + 0.16, 1.60, 2.58, 0.28, tag, size=9.5, bold=True, color=acc)
    add_text(s8, sx + 0.16, 1.88, 2.58, 0.45, ttl, size=13.5, bold=True, color=NAVY)
    add_bullets(s8, sx + 0.16, 2.42, 2.58, 3.15, pts, size=11.5, space_after=9)

add_rect(s8, 0.55, 5.95, 12.23, 0.90, SOFT_BLUE, ACCENT, 1)
add_text(s8, 0.80, 6.08, 11.7, 0.65,
         "What the Data Cannot Tell Us (Managed via Rollout): True payment share during SAT sync gaps, manual matching hours for the 29% of customers without analytics consent, and willingness to pay future fees — all explicitly instrumented in Q3.",
         size=11.5, bold=False, color=NAVY)


# ================= SLIDE 9: EXECUTION ROADMAP, GOVERNANCE & KILL TRIGGERS =================
s9 = prs.slides.add_slide(BLANK)
add_header(s9, "08 / EXECUTION ROADMAP & LEADERSHIP GOVERNANCE", "Phased Q3–Q4 Rollout, Hard Pivot Triggers & Operational Rigor", 9,
           "32 / 72 engineer-weeks allocated (40 wks buffer preserved) | Disciplined experimentation & payments risk governance")

add_rect(s9, 0.55, 1.32, 5.95, 5.48, WHITE, BORDER, 1)
add_box(s9, 0.55, 1.32, 5.95, 0.08, BLUE)
add_text(s9, 0.80, 1.55, 5.45, 0.34, "Q3–Q4 Execution Plan (Within 36 Eng-Wk/Q Cap)", size=14.5, bold=True, color=NAVY)
add_bullets(s9, 0.80, 2.02, 5.45, 4.5, [
    "Q3 Weeks 1–6 (Option F + Option A Stage 1): Ship true 5-state retention dashboard, launch mandatory-UUID bulk validation, and deploy automated next-day retry.",
    "Q3 Weeks 7–12 (Controlled Experiment): Roll out to 50% of at-risk mid-market accounts vs. control; measure unmatched rate (<4% target), support volume (-50%), and payment share.",
    "Q4 Weeks 1–12 (Option A Stage 2 + Scale): Ship multi-invoice & partial payment matching, migrate 100% of mid-market bulk payers, and run targeted CS win-back on 81 lapsed accounts (no discounts).",
    "Strategic Capacity Buffer: 40 engineer-weeks preserved for validated follow-ons (e.g., redesigning Collections without credit cannibalization)."
], size=12.5, space_after=10)

add_rect(s9, 6.83, 1.32, 5.95, 2.75, AMBER_BG, BORDER, 1)
add_box(s9, 6.83, 1.32, 5.95, 0.08, AMBER_TXT)
add_text(s9, 7.08, 1.52, 5.45, 0.32, "What Would Make Me Change Course (Kill Triggers)", size=14, bold=True, color=NAVY)
add_bullets(s9, 7.08, 1.92, 5.45, 2.0, [
    "Adoption / Efficacy: Stage 1 fails to drop mid-market unmatched rate below 8% within 6 weeks of launch.",
    "Retention Proof: Controlled experiment shows zero directional lift in payment share or retention after 1 quarter despite <5% unmatched.",
    "Market Shift: Fintech A or a major bank launches integrated invoice financing at <=1.5%."
], size=11.8, space_after=7)

add_rect(s9, 6.83, 4.25, 5.95, 2.55, WHITE, BORDER, 1)
add_box(s9, 6.83, 4.25, 5.95, 0.08, NAVY)
add_text(s9, 7.08, 4.45, 5.45, 0.32, "Product Governance: Human Judgment Over Raw AI", size=14, bold=True, color=NAVY)
add_bullets(s9, 7.08, 4.84, 5.45, 1.85, [
    "Data-Driven Calibration: Rejected a blind 30% risk threshold after proving the real churn cliff begins at 15%.",
    "Zero-Trust Financial Guardrails: Deterministic accounting links only — no probabilistic guessing on customer money.",
    "Payments Incident Readiness: Strict idempotency, Banxico CEP verification, and proactive client communication."
], size=11.8, space_after=7)

prs.save(str(OUT_PPTX))
print(f"Saved Senior PM Strategy Deck to {OUT_PPTX}")
