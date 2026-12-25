"""Build the Clara-branded 9-slide executive companion deck (2026-12-25-presentacion-billpay-mx.pptx).

Aligned to Clara's official brand identity:
- Deep Navy:    #031E4D
- Primary Blue: #0853B6
- Accent Blue:  #AAC2FE
- Light Canvas: #F6F8FC / #FFFFFF
- Official transparent PNG logos (clara-logo-white.png / clara-logo-navy.png)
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


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=TEXT_DARK, align=PP_ALIGN.LEFT):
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
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13, color=TEXT_DARK, space_after=8):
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
    # Top accent bar
    add_box(slide, 0, 0, 13.333, 0.08, BLUE)
    # Clara logo top-right
    if LOGO_NAVY.is_file():
        slide.shapes.add_picture(str(LOGO_NAVY), Inches(11.35), Inches(0.28), width=Inches(1.55))
    add_text(slide, 0.55, 0.24, 9.8, 0.3, kicker, size=10.5, bold=True, color=BLUE)
    add_text(slide, 0.55, 0.50, 10.6, 0.55, title, size=23, bold=True, color=NAVY)
    add_box(slide, 0.55, 1.12, 12.23, 0.02, ACCENT)
    # Footer
    add_text(slide, 0.55, 7.08, 11.2, 0.3, footer_text, size=9.5, color=MUTED)
    add_text(slide, 12.1, 7.08, 0.7, 0.3, f"{slide_num} / 9", size=9.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)


def add_kpi_card(slide, x, y, w, h, label, value, sub, accent=BLUE):
    add_rect(slide, x, y, w, h, WHITE, BORDER, 1)
    add_box(slide, x, y, w, 0.07, accent)
    add_text(slide, x + 0.18, y + 0.16, w - 0.36, 0.28, label.upper(), size=9.5, bold=True, color=MUTED)
    add_text(slide, x + 0.18, y + 0.44, w - 0.36, 0.48, value, size=24, bold=True, color=NAVY)
    add_text(slide, x + 0.18, y + 0.96, w - 0.36, 0.45, sub, size=10.5, color=MUTED)


# ================= SLIDE 1: COVER =================
s1 = prs.slides.add_slide(BLANK)
set_bg(s1, NAVY)
add_box(s1, 0, 0, 0.22, 7.5, BLUE)
add_box(s1, 0.22, 0, 0.06, 7.5, ACCENT)
if LOGO_WHITE.is_file():
    s1.shapes.add_picture(str(LOGO_WHITE), Inches(0.85), Inches(0.85), width=Inches(2.45))
add_text(s1, 0.85, 2.05, 11.5, 0.4, "PRODUCT LEAD CASE STUDY — PAYMENTS MEXICO (SPEI)", size=12, bold=True, color=ACCENT)
add_text(s1, 0.85, 2.50, 11.4, 1.3, "BillPay Mexico:\nTwo-Quarter Investment Bet", size=40, bold=True, color=WHITE)
add_text(
    s1, 0.85, 4.15, 10.6, 0.8,
    "Diagnosing true retention, quantifying mid-market reconciliation churn, and allocating 72 engineer-weeks across Q3–Q4 2026.",
    size=17, color=ACCENT
)
add_box(s1, 0.85, 5.35, 11.4, 0.02, BLUE)
add_text(s1, 0.85, 5.60, 11.4, 0.35, "Candidate: Juan Bustamante   |   Data Cut: Monday, July 6, 2026 (09:00 CDMX)", size=12.5, bold=True, color=WHITE)
add_text(s1, 0.85, 5.98, 11.4, 0.35, "100% Grounded in Clara's 8-CSV Packet  •  Aligned with One-Page Memo, PRD & Offline Git App", size=11.5, color=ACCENT)


# ================= SLIDE 2: EXECUTIVE CONCLUSION (BLUF) =================
s2 = prs.slides.add_slide(BLANK)
add_header(s2, "01 / EXECUTIVE CONCLUSION (2-MINUTE BLUF)", "Do Not Revive FIN0_120 — Fix Mid-Market Reconciliation First", 2,
           "Source: Clara BillPay Mexico 8-CSV Packet (Cut: 2026-07-06 09:00 CDMX) | All metrics computed deterministically")

add_kpi_card(s2, 0.55, 1.32, 2.9, 1.45, "True Mature Lapsed", "26.7%", "240 / 900 mature (vs 50.4% dashboard alarm)", NAVY)
add_kpi_card(s2, 3.66, 1.32, 2.9, 1.45, "Financing Margin Share", "99.4%", "MXN 7.80M net spread vs MXN 50.7K SPEI", BLUE)
add_kpi_card(s2, 6.77, 1.32, 2.9, 1.45, "Live At-Risk Active", "MXN 8.57M/yr", "152 ACTIVE cos (>=15% unm or >=60m)", RED_TXT)
add_kpi_card(s2, 9.88, 1.32, 2.9, 1.45, "2Q Bet Capacity", "32 / 72 wks", "Option A (24) + Option F (8) = MXN 1.12M", GREEN_TXT)

add_rect(s2, 0.55, 3.00, 12.23, 3.85, WHITE, BORDER, 1)
add_text(s2, 0.80, 3.18, 11.7, 0.35, "Core Strategic Recommendation for Q3–Q4 2026", size=14.5, bold=True, color=NAVY)
add_bullets(s2, 0.80, 3.60, 11.7, 3.1, [
    "Reject FIN0_120 revival (Option D): 56.7% of mature offer companies (170/300) have negative lifetime contribution and created the -27.2 pp month-5 retention cliff.",
    "Fix the broken dashboard (Option F, 8 eng-wks): 47.1% of the 454 'inactive' mature companies are false alarms (94 ACTIVE, 90 NOT_DUE, 30 INSUFFICIENT_DATA).",
    "Solve mid-market bulk reconciliation (Option A S1+S2, 24 eng-wks): Churn jumps 5.5x at >=15% unmatched; BULK_FILE_V2 already cut unmatched payments from 27.6% to 2.4% on PROV_A.",
    "Leave out B, C, D, E: Desktop ERP covers only 41.7% (8–12w cert); Prov A->B is redundant; Option C returns -MXN 433K net 12m before a 5x financing-spread cannibalization risk."
], size=13.5, space_after=11)


# ================= SLIDE 3: ECONOMICS & MEASUREMENT ILLUSION =================
s3 = prs.slides.add_slide(BLANK)
add_header(s3, "02 / ECONOMICS & MEASUREMENT ILLUSION", "99.4% of Gross Margin Is Financing — And 47% of 'Churn' Is Noise", 3,
           "Source: monthly_economics.csv, companies.csv, payments.csv, obligations.csv, data_coverage.csv")

add_rect(s3, 0.55, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s3, 0.55, 1.35, 5.95, 0.08, BLUE)
add_text(s3, 0.80, 1.58, 5.45, 0.35, "Where Clara Actually Makes Money (Q2 2026)", size=15, bold=True, color=NAVY)
add_bullets(s3, 0.80, 2.08, 5.45, 4.5, [
    "Net Financing Margin (1.5% spread): MXN 7,799,611 (99.4% of gross margin; MXN 10.43M fees - MXN 2.63M CoF).",
    "Net SPEI Payment Margin (MXN 9 - prov): MXN 50,730 (0.6% of gross margin) — less than Q2 support cost (MXN 58,920).",
    "Mid-Market Dominance: 51–250 (MXN 4.21M) + 251+ (MXN 1.33M) generate MXN 5.55M (71% of total Q2 contribution).",
    "Strategic Takeaway: BillPay is a working-capital financing business; SPEI + reconciliation is the workflow that protects it."
], size=13, space_after=12)

add_rect(s3, 6.83, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s3, 6.83, 1.35, 5.95, 0.08, NAVY)
add_text(s3, 7.08, 1.58, 5.45, 0.35, "Dashboard 30-Day Alarm vs. True Annex 1 States (900 Mature)", size=15, bold=True, color=NAVY)
add_bullets(s3, 7.08, 2.08, 5.45, 4.5, [
    "Dashboard 'Inactive' (no pay in 30d): 454 / 900 mature companies (50.4%).",
    "True LAPSED: 240 companies (26.7% of mature) — 135 from FIN0_120, 105 non-offer.",
    "False Alarm #1 — ACTIVE (94 cos): Paid between May 1 and June 5; not churned.",
    "False Alarm #2 — NOT_DUE (90 cos): Bimonthly RCV/INFONAVIT (E09), seasonal schools (E11), construction projects (E10).",
    "False Alarm #3 — INSUFFICIENT_DATA (30 cos): Expired/revoked SAT or ERP sync (E12)."
], size=13, space_after=11)


# ================= SLIDE 4: FIN0_120 CLIFF VS FINTECH A =================
s4 = prs.slides.add_slide(BLANK)
add_header(s4, "03 / TESTING SALES' HYPOTHESIS", "Month-5 Cliff Is FIN0_120 — Fintech A Had Zero OWN_FUNDS Impact", 4,
           "Source: dashboard_snapshot.csv, monthly_economics.csv, payments.csv, Annex 2 & Annex 4")

add_rect(s4, 0.55, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s4, 0.55, 1.35, 5.95, 0.08, RED_TXT)
add_text(s4, 0.80, 1.58, 5.45, 0.35, "FIN0_120 Promo Cliff & Negative Unit Economics", size=15, bold=True, color=NAVY)
add_bullets(s4, 0.80, 2.08, 5.45, 4.5, [
    "Cohort Cliff (P4 -> P5, day 120): Sep–Dec 2025 cohorts plunge 83.6% -> 56.4% (-27.2 pp); non-offer cohorts hold at 77.8% -> 76.6% (-1.2 pp).",
    "Destructive LTV: 170 of 300 mature offer companies (56.7%) have NEGATIVE lifetime contribution (vs. 1 of 600 non-offer).",
    "Lapsed Offer Pool: 135 LAPSED offer companies (112 SMB, 23 Mid) generated -MXN 121.9K net loss (97.5% credit-line usage during 0% promo).",
    "Direct Cost: MXN 0.79M cost of funds + MXN 3.2M foregone fees on MXN 158M financed."
], size=13, space_after=12)

add_rect(s4, 6.83, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s4, 6.83, 1.35, 5.95, 0.08, BLUE)
add_text(s4, 7.08, 1.58, 5.45, 0.35, "Fintech A (April 2026) & Exit Survey Selection Bias", size=15, bold=True, color=NAVY)
add_bullets(s4, 7.08, 2.08, 5.45, 4.5, [
    "Zero Post-April Collapse in OWN_FUNDS: Monthly settled OWN_FUNDS stayed flat — Jan: 942 | Feb: 962 | Mar: 1,107 | Apr: 1,030 | May: 1,100 | Jun: 1,047.",
    "Both Segments Stable: SMB OWN_FUNDS (Apr 423 -> Jun 431) and Mid-Market (Apr 607 -> Jun 616) show no migration shock.",
    "Flawed Exit Survey: 774 sends to 521 cos (240 hit >1x); only 58 replied (11.1%) and 31 (5.9%) picked 'price' — heavily biased toward exiting promo SMBs (E03).",
    "Competitive Moat: Fintech A has MXN 0 SPEI + card, but NO invoice inbox and NO credit line."
], size=13, space_after=12)


# ================= SLIDE 5: ROOT CAUSE — MID-MARKET RECONCILIATION =================
s5 = prs.slides.add_slide(BLANK)
add_header(s5, "04 / ROOT CAUSE — OPERATIONAL FRICTION", "Reconciliation Friction Triggers a 5.5x Churn Cliff in Mid-Market", 5,
           "Source: payments.csv, payment_allocations.csv, matching_sessions.csv, obligations.csv, Annex 3 (E02, E06)")

add_kpi_card(s5, 0.55, 1.32, 2.9, 1.42, "Churn Cliff (>=15% Unm)", "64.7% Lapsed", "vs 11.7% at 0–15% (5.5x jump; 100% at >=30%)", RED_TXT)
add_kpi_card(s5, 3.66, 1.32, 2.9, 1.42, "BULK_FILE | PROV_A", "27.6% Unm", "316 / 1,143 Q2 payments (PROV_B: 13.5%)", AMBER_TXT)
add_kpi_card(s5, 6.77, 1.32, 2.9, 1.42, "BULK_FILE_V2 Pilot", "1.3% Unm", "1 / 76 in June (PROV_A: 2.4%, PROV_B: 0.0%)", GREEN_TXT)
add_kpi_card(s5, 9.88, 1.32, 2.9, 1.42, "Lapsed Mid-Market Loss", "MXN 3.86M/yr", "81 non-offer 51+ cos (75% of lapsed value)", NAVY)

add_rect(s5, 0.55, 2.95, 12.23, 3.90, WHITE, BORDER, 1)
add_text(s5, 0.80, 3.15, 11.7, 0.35, "Mechanism & Live Revenue Bleeding Right Now", size=14.5, bold=True, color=NAVY)
add_bullets(s5, 0.80, 3.58, 11.7, 3.1, [
    "Why it breaks: BULK_FILE leaves CFDI UUID optional; PROV_A sends 1 consolidated line same-day and per-transfer detail next business day — AFTER Clara's single-pass matcher has already run. Multi-invoice payments fail 50.0% (11/22 in Q2).",
    "Natural Experiment Validation (June 2026): 32 pilot companies (31 mid-market) cut unmatched rates to 1.3% on BULK_FILE_V2 (while old BULK_FILE still failed 32.5% in the same month) and halved support contacts (18.5 -> 9.0/mo).",
    "Silent Churn in Active Accounts: 152 currently ACTIVE accounts (>=15% unmatched or >=60 manual mins in Q2) generate MXN 2.14M/quarter (MXN 8.57M/yr) and already lost -5.0 to -7.6 pp of billpay_share from Q1 to Q2.",
    "Explicit Data Limits: 30 INSUFFICIENT_DATA gaps + 10,423 UNKNOWN obligations hide true share; 29.2% of companies have analytics_consent = N (invisible in matching_sessions.csv)."
], size=13, space_after=10)


# ================= SLIDE 6: MEXICO MARKET & ICP POSITIONING =================
s6 = prs.slides.add_slide(BLANK)
add_header(s6, "05 / MEXICO MARKET & COMPETITIVE POSITIONING", "Who Buys, Who Uses, and Why Clara Beats Banks & ERPs", 6,
           "Source: Annex 6 (2025 survey of 300 MX finance leads, 20–500 employees) & Annex 3 (E01–E08)")

cards = [
    ("SMBs (1–50 Employees)", BLUE, [
        "Buyer: Business owner — optimizes for cash / paying later.",
        "User: Often an external accounting firm via bank portal (17% of market).",
        "Economics: Only 29% of Q2 contribution; high MXN 9 SPEI sensitivity when not financing.",
        "Rule: Never subsidize own-funds SMBs with blanket promos."
    ]),
    ("Mid-Market (51+ Employees)", NAVY, [
        "Buyer: Finance Director / Controller (71% of Q2 contribution: MXN 5.55M).",
        "User: AP Analyst executing weekly batches under month-end close pressure.",
        "Pain: Loves credit line (E02) but abandons Clara when manual reconciliation breaks ERP close (E06).",
        "Rule: Core ICP for Q3–Q4 retention investment."
    ]),
    ("Why Clara Wins vs. Alternatives", GREEN_TXT, [
        "Bank Portal (52%): Free/cheap SPEI, zero invoice matching, no embedded invoice credit.",
        "ERP (21%) & Software B (MXN 3.9K/mo): Reconcile well, but cannot move money or finance.",
        "Fintech A: MXN 0 SPEI + card, no financing, no SAT invoice inbox.",
        "Clara's Moat: Credit + SPEI + SAT/ERP Matching + Card in one workflow — if matching works."
    ]),
]
for i, (hdr, acc, pts) in enumerate(cards):
    cx = 0.55 + i * 4.18
    add_rect(s6, cx, 1.35, 3.92, 5.45, WHITE, BORDER, 1)
    add_box(s6, cx, 1.35, 3.92, 0.08, acc)
    add_text(s6, cx + 0.22, 1.58, 3.48, 0.38, hdr, size=14.5, bold=True, color=NAVY)
    add_bullets(s6, cx + 0.22, 2.08, 3.48, 4.5, pts, size=12.5, space_after=11)


# ================= SLIDE 7: 2Q BET & SAME-MEASURE COMPARISON =================
s7 = prs.slides.add_slide(BLANK)
add_header(s7, "06 / TWO-QUARTER BET & SAME-MEASURE FINANCIAL COMPARISON", "Option A + F Delivers +MXN 1.03M Net vs. Option C's -MXN 433K", 7,
           "[MODEL / ASSUMPTION] Same Measure: 12-Month Risk-Adjusted Incremental Contribution Net of Full Imputed Cost (Eng-wks x MXN 28K + Ext Budget)")

# Table
rows_data = [
    ["Option", "Eng (72)", "Des (12)", "CS (160h)", "Ext (900K)", "Imputed Cost", "12m Risk-Adj Net*", "Payback", "Decision"],
    ["A. Link every payment (S1+S2)", "24", "4", "60", "180K", "MXN 852K", "+MXN 1.03M (A+F)", "~6.3 mo", "DO (Q3–Q4)"],
    ["F. Measurement & experiment", "8", "1", "10", "40K", "MXN 264K", "Enabler (gates rollout)", "—", "DO (Q3)"],
    ["C. Collections pilot (25 cos)", "16", "2", "30", "150K", "MXN 598K", "-MXN 433K (pre-cannib.)", ">21 mo", "LEAVE OUT"],
    ["B. Desktop ERP integration", "32", "6", "40", "260K", "MXN 1,156K", "41.7% (145/348); 8–12w cert", "—", "LEAVE OUT"],
    ["D. Price & win-back", "8", "2", "40", "240K", "MXN 464K", "Negative ROI (FIN0_120)", "—", "LEAVE OUT"],
    ["E. Migrate Prov A -> Prov B", "14", "1", "30", "120K", "MXN 512K", "Redundant; +5.1K/yr + re-sign", "—", "LEAVE OUT"],
]
tbl_shape = s7.shapes.add_table(len(rows_data), 9, Inches(0.55), Inches(1.32), Inches(12.23), Inches(3.25))
tbl = tbl_shape.table
col_w = [2.65, 0.85, 0.85, 0.90, 0.95, 1.25, 2.38, 1.05, 1.35]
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
        p.alignment = PP_ALIGN.RIGHT if c_i in (1, 2, 3, 4, 5, 7) else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = val
        run.font.name = "Helvetica Neue"
        run.font.size = Pt(10.5 if r_i == 0 else 10)
        run.font.bold = (r_i == 0 or c_i in (0, 8) or (r_i in (1, 3) and c_i == 6))
        if r_i == 0:
            run.font.color.rgb = WHITE
        elif r_i in (1, 2) and c_i in (6, 8):
            run.font.color.rgb = GREEN_TXT
        elif r_i == 3 and c_i in (6, 8):
            run.font.color.rgb = RED_TXT
        else:
            run.font.color.rgb = TEXT_DARK

add_rect(s7, 0.55, 4.78, 6.0, 2.1, WHITE, BORDER, 1)
add_box(s7, 0.55, 4.78, 6.0, 0.06, RED_TXT)
add_text(s7, 0.75, 4.92, 5.6, 0.3, "Why Option C Loses on the Same Measure", size=12.5, bold=True, color=NAVY)
add_bullets(s7, 0.75, 5.25, 5.6, 1.55, [
    "Small Upside: MXN 9M/mo x 0.3% = MXN 27K/mo (+~0.5K SPEI) = MXN 330K/yr max (MXN 165K risk-adj at 50% ramp/fee acceptance).",
    "5x Cannibalization Risk: Funding suppliers from collections BEFORE touching the credit line swaps 1.5% net financing margin for 0.3%.",
    "Dependency: Blocked 6–10 wks on Lending credit policy."
], size=11, space_after=5)

add_rect(s7, 6.78, 4.78, 6.0, 2.1, AMBER_BG, BORDER, 1)
add_box(s7, 6.78, 4.78, 6.0, 0.06, AMBER_TXT)
add_text(s7, 6.98, 4.92, 5.6, 0.3, "What Would Make Me Change Course (Kill Triggers)", size=12.5, bold=True, color=NAVY)
add_bullets(s7, 6.98, 5.25, 5.6, 1.55, [
    "Trigger 1: Stage 1 fails to drop mid-market not_auto_matched_share <8% within 6 weeks of rollout.",
    "Trigger 2: Option F controlled experiment shows zero directional lift in billpay_share_3m or retention after 1 quarter despite <5% unmatched.",
    "Trigger 3: Fintech A or a bank launches invoice financing <=1.5%."
], size=11, space_after=5)


# ================= SLIDE 8: END-TO-END SENIOR PM FEATURE =================
s8 = prs.slides.add_slide(BLANK)
add_header(s8, "07 / END-TO-END PRODUCT FEATURE (PRD + WORKING PROTOTYPE)", "Pre-Flight Bulk File V2 Validator & Next-Day Reconciliation Engine", 8,
           "Repo: clara-billpay-case (Python 3.9+ stdlib, 100% offline) | Full PRD + Mermaid Happy Path + 12 Edge Cases in docs/")

add_rect(s8, 0.55, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s8, 0.55, 1.35, 5.95, 0.08, BLUE)
add_text(s8, 0.80, 1.58, 5.45, 0.35, "1. Pre-Flight Bulk File V2 Validator (Before SPEI)", size=14.5, bold=True, color=NAVY)
add_bullets(s8, 0.80, 2.05, 5.45, 4.5, [
    "Mandatory CFDI UUID Enforcement: Validates every uploaded row against obligations.csv & data_coverage.csv before money moves.",
    "Hard Safety Blocks: Prevents double-payments (ERR_ALREADY_SETTLED), duplicate rows in batch, overpayments, and supplier mismatch.",
    "Stage 2 Native Support: Validates multi-invoice bundles (OBL-1;OBL-2) and flags PPD partial payments for explicit confirmation.",
    "Zero Silent Guessing: Proposes exact single candidate UUIDs for 1-click lock; routes identical-amount ties to AMBIGUOUS_CANDIDATES."
], size=12.5, space_after=11)

add_rect(s8, 6.83, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s8, 6.83, 1.35, 5.95, 0.08, GREEN_TXT)
add_text(s8, 7.08, 1.58, 5.45, 0.35, "2. Next-Day Retry Engine & Real-Data Impact", size=14.5, bold=True, color=NAVY)
add_bullets(s8, 7.08, 2.05, 5.45, 4.5, [
    "Deterministic 3-Pass Retry: Pass 1 (1-to-1 exact match on PROV_A T+1 detail) -> Pass 2 (2–3 invoice same-supplier bundle) -> Pass 3 (partial flag).",
    "Real-Data Simulation Result: Cuts Q2 unmatched rate from 9.27% -> 0.15% (812 / 825 payments deterministically recovered; 0 ambiguous auto-links).",
    "Offline Clara Workbench UI: Single command generates deterministic Annex 1 company_review.csv + interactive HTML workbench.",
    "Live-Edit Ready: 10 unit tests run in 0.017s; tunable ReconciliationConfig & TriageConfig dataclasses."
], size=12.5, space_after=11)


# ================= SLIDE 9: AI AUDIT LOG & INCIDENT PLAYBOOK =================
s9 = prs.slides.add_slide(BLANK)
add_header(s9, "08 / AI VERIFICATION LOG & SPEI INCIDENT READINESS", "Human Product Rigor: AI Outputs Discarded & Live SPEI Playbook", 9,
           "Session Blocks #4 & #5: Verified AI audit trail + 5-step SPEI incident response without AI")

add_rect(s9, 0.55, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s9, 0.55, 1.35, 5.95, 0.08, NAVY)
add_text(s9, 0.80, 1.58, 5.45, 0.35, "AI Outputs Audited, Corrected, or Discarded", size=14.5, bold=True, color=NAVY)
add_bullets(s9, 0.80, 2.05, 5.45, 4.5, [
    "1. Blind 30% Unmatched Threshold (Discarded): Early draft set risk threshold at 30%; real CSVs proved 100% at >=30% already churned and real cliff starts at 15%.",
    "2. Passive CS Triage CSV (Replaced): Upgraded to an end-to-end Pre-Flight Validator + Next-Day Retry Engine backed by a full Senior PM PRD.",
    "3. Closed Upper-Bound Timestamps (Fixed): Switched metrics.py to half-open intervals (< 2026-07-01 / < 2026-07-06) with regression tests.",
    "4. Option C Revenue Without Cannibalization (Corrected): Caught the 5x spread risk (0.3% vs 1.5% financing) from real margin mix."
], size=12.2, space_after=10)

add_rect(s9, 6.83, 1.35, 5.95, 5.45, WHITE, BORDER, 1)
add_box(s9, 6.83, 1.35, 5.95, 0.08, BLUE)
add_text(s9, 7.08, 1.58, 5.45, 0.35, "SPEI Payments Incident Playbook (5 Steps, No AI)", size=14.5, bold=True, color=NAVY)
add_bullets(s9, 7.08, 2.05, 5.45, 4.5, [
    "1. Contain (0–15m): Circuit-break affected rail/provider; size blast radius (MXN, OWN_FUNDS vs CREDIT_LINE); enforce strict idempotency (never auto-retry PENDING).",
    "2. Diagnose SPEI (15–45m): Check clave de rastreo + Banxico CEP (LIQUIDADO / DEVUELTO / EN PROCESO); reconcile PROV_A batch individually with Ops.",
    "3. Protect Ledger & Credit: Reverse failed CREDIT_LINE draws + 2% fee + MXN 9 fee; never credit OWN_FUNDS until return is irrevocable.",
    "4. Communicate (q30m): Proactive client updates before CS calls; single internal status channel.",
    "5. Post-Mortem (24–72h): Cent-to-cent ledger reconciliation + structural guardrails."
], size=12.2, space_after=9)

prs.save(str(OUT_PPTX))
print(f"Saved Clara-branded deck to {OUT_PPTX}")
