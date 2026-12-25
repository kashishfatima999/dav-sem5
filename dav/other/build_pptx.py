import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# -------------------------------------------------------------
# Color Palette & Pairings as strictly defined by user
# -------------------------------------------------------------
# 1. Midnight Forest (Deep commanding forest green)
C_MIDNIGHT = RGBColor(0x2C, 0x36, 0x1D)
# 2. Muted Rust (Warm, earthy terracotta)
C_RUST = RGBColor(0x96, 0x51, 0x32)
# 3. Warm Sand (Soft, sophisticated neutral beige)
C_SAND = RGBColor(0xCD, 0xB6, 0x94)
# 4. Dusty Sage (Muted, organic olive-sage green)
C_SAGE = RGBColor(0x97, 0x91, 0x6D)
# Pure White (for tiny high-contrast badge text if needed)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]  # Blank slide

def set_slide_background(slide, color):
    bg_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
    )
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = color
    bg_shape.line.fill.background()
    return bg_shape

def add_header(slide, tag_text, title_text, subtitle_text, dark_mode=True):
    # Tag / Badge
    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(8), Inches(0.35))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = tag_text.upper()
    p_tag.font.size = Pt(11)
    p_tag.font.bold = True
    p_tag.font.name = "Calibri"
    p_tag.font.color.rgb = C_RUST if not dark_mode else C_SAGE

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.5), Inches(0.75))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.size = Pt(26)
    p_title.font.bold = True
    p_title.font.name = "Georgia"
    p_title.font.color.rgb = C_SAND if dark_mode else C_MIDNIGHT

    # Subtitle
    if subtitle_text:
        sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.5), Inches(0.45))
        tf_sub = sub_box.text_frame
        tf_sub.word_wrap = True
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = subtitle_text
        p_sub.font.size = Pt(13.5)
        p_sub.font.name = "Calibri"
        p_sub.font.color.rgb = C_SAGE if dark_mode else C_MIDNIGHT

# =============================================================
# SLIDE 1: COVER PAGE (Dark Mode Base: Midnight Forest)
# =============================================================
s1 = prs.slides.add_slide(blank_layout)
set_slide_background(s1, C_MIDNIGHT)

# Outer Architectural Framing Card (Warm Sand stroke)
frame1 = s1.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.65), Inches(11.833), Inches(6.2)
)
frame1.fill.solid()
frame1.fill.fore_color.rgb = C_MIDNIGHT
frame1.line.color.rgb = C_SAND
frame1.line.width = Pt(1.5)

# Badge (Accent Pair B: Dusty Sage base with Muted Rust text/accent)
badge1 = s1.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.15), Inches(4.5), Inches(0.4)
)
badge1.fill.solid()
badge1.fill.fore_color.rgb = C_SAGE
badge1.line.fill.background()
tf_b1 = badge1.text_frame
p_b1 = tf_b1.paragraphs[0]
p_b1.text = "DS-3001 · DATA ANALYSIS & VISUALIZATION"
p_b1.alignment = PP_ALIGN.CENTER
p_b1.font.size = Pt(11)
p_b1.font.bold = True
p_b1.font.color.rgb = C_RUST
p_b1.font.name = "Calibri"

# Main Title (Warm Sand on Midnight Forest)
t1_box = s1.shapes.add_textbox(Inches(1.2), Inches(1.75), Inches(7.5), Inches(2.2))
tf1 = t1_box.text_frame
tf1.word_wrap = True
p1 = tf1.paragraphs[0]
p1.text = "HOW A BAD CHART CAUSED A SPACE SHUTTLE DISASTER"
p1.font.size = Pt(32)
p1.font.bold = True
p1.font.name = "Georgia"
p1.font.color.rgb = C_SAND

# Subtitle
sub1_box = s1.shapes.add_textbox(Inches(1.2), Inches(3.85), Inches(7.2), Inches(1.0))
tf_sub1 = sub1_box.text_frame
tf_sub1.word_wrap = True
p_sub1 = tf_sub1.paragraphs[0]
p_sub1.text = "The Life-or-Death Stakes of Data Visualization, Cognitive Clutter, and Context"
p_sub1.font.size = Pt(16)
p_sub1.font.name = "Calibri"
p_sub1.font.color.rgb = C_SAGE

# Presenter Card (Accent Pair A: Muted Rust background block with Warm Sand text & Dusty Sage badge)
pres_card = s1.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(4.9), Inches(5.8), Inches(1.4)
)
pres_card.fill.solid()
pres_card.fill.fore_color.rgb = C_RUST
pres_card.line.color.rgb = C_SAGE
pres_card.line.width = Pt(1.5)

tf_pres = pres_card.text_frame
tf_pres.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_pres.word_wrap = True

p_pres0 = tf_pres.paragraphs[0]
p_pres0.text = "PRESENTER"
p_pres0.font.size = Pt(10)
p_pres0.font.bold = True
p_pres0.font.color.rgb = C_SAGE
p_pres0.font.name = "Calibri"

p_pres1 = tf_pres.add_paragraph()
p_pres1.text = "Kashish Fatima  ·  Roll No: 24L-2605"
p_pres1.font.size = Pt(16)
p_pres1.font.bold = True
p_pres1.font.color.rgb = C_SAND
p_pres1.font.name = "Georgia"

p_pres2 = tf_pres.add_paragraph()
p_pres2.text = "FAST NUCES Lahore  ·  Fall 2026"
p_pres2.font.size = Pt(12)
p_pres2.font.color.rgb = C_SAND
p_pres2.font.name = "Calibri"

# Challenger Photo on the Right
img_path = "d:/github-drive/fast-data-science/dav/challenger_explosion.jpg"
if os.path.exists(img_path):
    s1.shapes.add_picture(img_path, Inches(8.7), Inches(1.15), width=Inches(3.4))


# =============================================================
# SLIDE 2: THE 73 SECONDS & THE WARNING (Light Mode Base: Warm Sand)
# =============================================================
s2 = prs.slides.add_slide(blank_layout)
set_slide_background(s2, C_SAND)

add_header(s2, "The Incident · 73 Seconds", "THE FREEZE & THE UNHEARD WARNING", 
           "January 28, 1986 — The data was in the room, but the visualization failed.", dark_mode=False)

# Left Column (Midnight Forest container with Warm Sand text)
left_card = s2.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.1), Inches(5.6), Inches(4.6)
)
left_card.fill.solid()
left_card.fill.fore_color.rgb = C_MIDNIGHT
left_card.line.fill.background()

tf_lc = left_card.text_frame
tf_lc.word_wrap = True
tf_lc.margin_left = Inches(0.4)
tf_lc.margin_right = Inches(0.4)
tf_lc.margin_top = Inches(0.4)

p_lc_t = tf_lc.paragraphs[0]
p_lc_t.text = "THE PHYSICAL REALITY"
p_lc_t.font.size = Pt(13)
p_lc_t.font.bold = True
p_lc_t.font.color.rgb = C_SAGE
p_lc_t.font.name = "Calibri"

bullets_left = [
    ("Launchpad Morning at 29°F (-1.7°C):", " Over 20 degrees colder than ANY launch in NASA history. The launchpad was covered in icicles."),
    ("Loss of Elasticity:", " Cold caused the rubber O-rings in the solid rocket booster to stiffen, failing to seal the joint gap upon ignition."),
    ("The 73 Seconds:", " Hot exhaust gas escaped, rupturing the external liquid fuel tank. 7 astronauts lost their lives.")
]
for title_b, desc_b in bullets_left:
    p_b = tf_lc.add_paragraph()
    p_b.space_before = Pt(14)
    run1 = p_b.add_run()
    run1.text = "• " + title_b
    run1.font.bold = True
    run1.font.size = Pt(13)
    run1.font.color.rgb = C_SAND
    run2 = p_b.add_run()
    run2.text = desc_b
    run2.font.size = Pt(12.5)
    run2.font.color.rgb = C_SAND

# Right Column (Dusty Sage container with Muted Rust accent - Accent Pair B)
right_card = s2.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.1), Inches(5.7), Inches(4.6)
)
right_card.fill.solid()
right_card.fill.fore_color.rgb = C_SAGE
right_card.line.fill.background()

tf_rc = right_card.text_frame
tf_rc.word_wrap = True
tf_rc.margin_left = Inches(0.4)
tf_rc.margin_right = Inches(0.4)
tf_rc.margin_top = Inches(0.4)

p_rc_t = tf_rc.paragraphs[0]
p_rc_t.text = "THE COMMUNICATION PARADOX"
p_rc_t.font.size = Pt(13)
p_rc_t.font.bold = True
p_rc_t.font.color.rgb = C_RUST
p_rc_t.font.name = "Calibri"

bullets_right = [
    ("Engineers Knew the Risk:", " The night before, contractor Morton Thiokol held an emergency 2-hour teleconference with NASA urging an immediate launch abort."),
    ("13 Faxed Telemetry Pages:", " Engineers transmitted 13 pages of data. Yet, after reviewing them, NASA officials concluded: 'The data does not prove a temperature correlation.'"),
    ("The Haunting Question:", " If the engineers had the truth in their hands, why did their visualization fail to convince the decision-makers?")
]
for title_r, desc_r in bullets_right:
    p_r = tf_rc.add_paragraph()
    p_r.space_before = Pt(14)
    run1 = p_r.add_run()
    run1.text = "• " + title_r
    run1.font.bold = True
    run1.font.size = Pt(13)
    run1.font.color.rgb = C_RUST
    run2 = p_r.add_run()
    run2.text = desc_r
    run2.font.size = Pt(12.5)
    run2.font.color.rgb = C_MIDNIGHT


# =============================================================
# SLIDE 3: COGNITIVE CLUTTER (Dark Mode Base: Midnight Forest)
# =============================================================
s3 = prs.slides.add_slide(blank_layout)
set_slide_background(s3, C_MIDNIGHT)

add_header(s3, "Cognitive Clutter · Week 11", "THE FATAL CLUTTER: HOW TABLES CONCEAL PATTERNS", 
           "Storytelling with Data · Chapter 3: Clutter is Your Enemy", dark_mode=True)

# Card 1: Tabular Gridlock (Warm Sand stroke on Midnight Forest)
c3_1 = s3.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.1), Inches(5.7), Inches(4.6)
)
c3_1.fill.solid()
c3_1.fill.fore_color.rgb = C_MIDNIGHT
c3_1.line.color.rgb = C_SAND
c3_1.line.width = Pt(1.5)

tf3_1 = c3_1.text_frame
tf3_1.word_wrap = True
tf3_1.margin_left = Inches(0.4)
tf3_1.margin_right = Inches(0.4)
tf3_1.margin_top = Inches(0.4)

p3_1_h = tf3_1.paragraphs[0]
p3_1_h.text = "1. TRAPPED IN TABULAR GRIDLOCK"
p3_1_h.font.size = Pt(14)
p3_1_h.font.bold = True
p3_1_h.font.color.rgb = C_SAND

pts3_1 = [
    ("Tables are for lookup, not trends:", " The human visual cortex cannot compute bivariate relationships across rows and columns of text under high stress."),
    ("13 Faxed Telemetry Pages:", " Historical flight data was scattered across disparate memos, handwritten margin notes, and equipment serial checklists."),
    ("Cognitive Bandwidth Depleted:", " Under deadline pressure, decision-makers cannot do mental statistical modeling.")
]
for head, desc in pts3_1:
    p = tf3_1.add_paragraph()
    p.space_before = Pt(16)
    r1 = p.add_run()
    r1.text = "• " + head
    r1.font.bold = True
    r1.font.size = Pt(13)
    r1.font.color.rgb = C_SAND
    r2 = p.add_run()
    r2.text = desc
    r2.font.size = Pt(12)
    r2.font.color.rgb = C_SAND

# Card 2: Signal Drowned (Muted Rust base with Dusty Sage accents - Accent Pair A)
c3_2 = s3.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.1), Inches(5.7), Inches(4.6)
)
c3_2.fill.solid()
c3_2.fill.fore_color.rgb = C_RUST
c3_2.line.color.rgb = C_SAGE
c3_2.line.width = Pt(1.5)

tf3_2 = c3_2.text_frame
tf3_2.word_wrap = True
tf3_2.margin_left = Inches(0.4)
tf3_2.margin_right = Inches(0.4)
tf3_2.margin_top = Inches(0.4)

p3_2_h = tf3_2.paragraphs[0]
p3_2_h.text = "2. SIGNAL DROWNED IN NON-DATA INK"
p3_2_h.font.size = Pt(14)
p3_2_h.font.bold = True
p3_2_h.font.color.rgb = C_SAGE

pts3_2 = [
    ("Irrelevant Technical Noise:", " Telefax pages were dominated by rocket motor serial IDs, nozzle torque angle tolerances, and delivery timestamps."),
    ("The Missing Signal:", " The single life-or-death variable — ambient launch temperature — was buried as a footnote in text."),
    ("Tufte's Law Violated:", " Non-data ink dominated the visual real estate, pushing the data-ink ratio close to zero.")
]
for head, desc in pts3_2:
    p = tf3_2.add_paragraph()
    p.space_before = Pt(16)
    r1 = p.add_run()
    r1.text = "• " + head
    r1.font.bold = True
    r1.font.size = Pt(13)
    r1.font.color.rgb = C_SAGE
    r2 = p.add_run()
    r2.text = desc
    r2.font.size = Pt(12)
    r2.font.color.rgb = C_SAND


# =============================================================
# SLIDE 4: CHART 1 - WHAT NASA SAW (Dark Mode Base: Midnight Forest)
# =============================================================
s4 = prs.slides.add_slide(blank_layout)
set_slide_background(s4, C_MIDNIGHT)

add_header(s4, "The Flawed Visual · Week 11 Ch 1", "WHAT NASA SAW: THE SURVIVORSHIP TRAP", 
           "How dropping the safe launches destroyed the baseline context and masked the correlation.", dark_mode=True)

# Left Side: Insert Chart 1 Image
chart1_path = "d:/github-drive/fast-data-science/dav/chart1_misleading.png"
if os.path.exists(chart1_path):
    s4.shapes.add_picture(chart1_path, Inches(0.8), Inches(2.0), width=Inches(6.4))

# Right Side: Analytical Commentary Box (Warm Sand stroke on Midnight Forest)
c4_box = s4.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(2.0), Inches(5.0), Inches(4.7)
)
c4_box.fill.solid()
c4_box.fill.fore_color.rgb = C_MIDNIGHT
c4_box.line.color.rgb = C_SAND
c4_box.line.width = Pt(1.5)

tf4 = c4_box.text_frame
tf4.word_wrap = True
tf4.margin_left = Inches(0.35)
tf4.margin_right = Inches(0.35)
tf4.margin_top = Inches(0.35)

p4_h = tf4.paragraphs[0]
p4_h.text = "ANATOMY OF A MISLEADING CHART"
p4_h.font.size = Pt(13)
p4_h.font.bold = True
p4_h.font.color.rgb = C_RUST

pts4 = [
    ("The Selection Error:", " Engineers plotted ONLY the 7 flights that had recorded O-ring damage."),
    ("The Missing Denominator:", " They omitted all 17 previous flights with ZERO damage!"),
    ("The Apparent Flat Trend:", " Looking only at damaged flights, incidents occurred at 53°F, 58°F, 70°F, and 75°F. It appeared as a random scatter cloud (m ≈ 0)."),
    ("NASA's Fatal Inference:", " 'O-rings fail in warm weather too. Temperature does not predict damage.' Launch approved.")
]
for h, d in pts4:
    p = tf4.add_paragraph()
    p.space_before = Pt(12)
    r1 = p.add_run()
    r1.text = "• " + h
    r1.font.bold = True
    r1.font.size = Pt(12)
    r1.font.color.rgb = C_SAND
    r2 = p.add_run()
    r2.text = d
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = C_SAND


# =============================================================
# SLIDE 5: CHART 2 - TUFTE'S RECONSTRUCTION (Dark Mode Base)
# =============================================================
s5 = prs.slides.add_slide(blank_layout)
set_slide_background(s5, C_MIDNIGHT)

add_header(s5, "The Complete Picture · Week 11 Ch 2", "THE CHART THAT WOULD HAVE SAVED THEM", 
           "Edward Tufte's Reconstruction: Plotting all 24 launches exposes the risk instantly.", dark_mode=True)

# Left Side: Insert Chart 2 Image
chart2_path = "d:/github-drive/fast-data-science/dav/chart2_tufte_solution.png"
if os.path.exists(chart2_path):
    s5.shapes.add_picture(chart2_path, Inches(0.8), Inches(2.0), width=Inches(6.4))

# Right Side: Analytical Commentary Box (Warm Sand stroke on Midnight Forest)
c5_box = s5.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(2.0), Inches(5.0), Inches(4.7)
)
c5_box.fill.solid()
c5_box.fill.fore_color.rgb = C_MIDNIGHT
c5_box.line.color.rgb = C_SAND
c5_box.line.width = Pt(1.5)

tf5 = c5_box.text_frame
tf5.word_wrap = True
tf5.margin_left = Inches(0.35)
tf5.margin_right = Inches(0.35)
tf5.margin_top = Inches(0.35)

p5_h = tf5.paragraphs[0]
p5_h.text = "THE POWER OF CONTEXT"
p5_h.font.size = Pt(13)
p5_h.font.bold = True
p5_h.font.color.rgb = C_SAGE

pts5 = [
    ("Context Restored:", " Plotting the 17 zero-damage flights (sage dots) shows they all cluster safely between 66°F and 81°F."),
    ("The Exponential Threshold:", " Below 65°F, damage probability spikes sharply. Every single cold launch suffered distress."),
    ("The 29°F Danger Zone:", " The launch morning forecast (29°F) was over 20 degrees colder than ANY launch in history."),
    ("Instant Decision:", " One glance at this 2D scatter plot makes the catastrophic danger undeniable in 5 seconds.")
]
for h, d in pts5:
    p = tf5.add_paragraph()
    p.space_before = Pt(12)
    r1 = p.add_run()
    r1.text = "• " + h
    r1.font.bold = True
    r1.font.size = Pt(12)
    r1.font.color.rgb = C_SAND
    r2 = p.add_run()
    r2.text = d
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = C_SAND


# =============================================================
# SLIDE 6: DIRECT SYLLABUS ALIGNMENT (Light Mode Base: Warm Sand)
# =============================================================
s6 = prs.slides.add_slide(blank_layout)
set_slide_background(s6, C_SAND)

add_header(s6, "Course Alignment · The 3 Pillars", "THE THREE VISUAL LAWS OF OUR DAV SYLLABUS", 
           "How the Challenger disaster proves every single principle taught in Week 11.", dark_mode=False)

pillars = [
    ("1. CONTEXT IS KING", "STORYTELLING WITH DATA · CH 1",
     "A rate requires a denominator. Omitting the 17 zero-damage flights destroyed the comparative baseline and led directly to fatal misinterpretation.", C_MIDNIGHT, C_SAND),
    ("2. RIGHT VISUAL GEOMETRY", "STORYTELLING WITH DATA · CH 2",
     "Tables conceal correlations; continuous Cartesian coordinate plots reveal causal mechanisms. Position on a common scale is human perception's most accurate channel.", C_SAGE, C_RUST),
    ("3. CLUTTER IS FATAL", "STORYTELLING WITH DATA · CH 3",
     "Excessive non-data ink drains cognitive bandwidth. When critical temperature signals are buried beneath rocket motor serial codes, human decisions fail.", C_MIDNIGHT, C_SAND)
]

for idx, (p_title, p_sub, p_desc, bg_c, text_c) in enumerate(pillars):
    x_pos = Inches(0.8 + idx * 4.0)
    card_p = s6.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x_pos, Inches(2.1), Inches(3.7), Inches(4.6)
    )
    card_p.fill.solid()
    card_p.fill.fore_color.rgb = bg_c
    card_p.line.fill.background()

    tf_p = card_p.text_frame
    tf_p.word_wrap = True
    tf_p.margin_left = Inches(0.3)
    tf_p.margin_right = Inches(0.3)
    tf_p.margin_top = Inches(0.35)

    p0 = tf_p.paragraphs[0]
    p0.text = p_title
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = text_c

    p1 = tf_p.add_paragraph()
    p1.space_before = Pt(6)
    p1.text = p_sub
    p1.font.size = Pt(9.5)
    p1.font.bold = True
    p1.font.color.rgb = C_RUST if bg_c == C_MIDNIGHT else C_MIDNIGHT

    p2 = tf_p.add_paragraph()
    p2.space_before = Pt(18)
    p2.text = p_desc
    p2.font.size = Pt(12)
    p2.font.color.rgb = text_c if bg_c != C_SAGE else C_MIDNIGHT


# =============================================================
# SLIDE 7: CONCLUSION & 5-WORD TAKEAWAY (Dark Mode Base)
# =============================================================
s7 = prs.slides.add_slide(blank_layout)
set_slide_background(s7, C_MIDNIGHT)

# Hero Takeaway Banner (Muted Rust block with Dusty Sage accent - Accent Pair A)
banner = s7.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.2), Inches(10.933), Inches(3.2)
)
banner.fill.solid()
banner.fill.fore_color.rgb = C_RUST
banner.line.color.rgb = C_SAGE
banner.line.width = Pt(2.0)

tf_ban = banner.text_frame
tf_ban.word_wrap = True
tf_ban.vertical_anchor = MSO_ANCHOR.MIDDLE

p_b0 = tf_ban.paragraphs[0]
p_b0.text = "THE 5-WORD EXAM-STYLE TAKEAWAY"
p_b0.alignment = PP_ALIGN.CENTER
p_b0.font.size = Pt(12)
p_b0.font.bold = True
p_b0.font.color.rgb = C_SAGE

p_b1 = tf_ban.add_paragraph()
p_b1.space_before = Pt(10)
p_b1.text = "\"VISUAL FRAMING DECIDES HUMAN LIVES.\""
p_b1.alignment = PP_ALIGN.CENTER
p_b1.font.size = Pt(32)
p_b1.font.bold = True
p_b1.font.color.rgb = C_SAND
p_b1.font.name = "Georgia"

p_b2 = tf_ban.add_paragraph()
p_b2.space_before = Pt(12)
p_b2.text = "Data visualization is not an artistic decoration added after analysis is done.\nIt is the primary lens through which high-stakes decisions are made."
p_b2.alignment = PP_ALIGN.CENTER
p_b2.font.size = Pt(13)
p_b2.font.color.rgb = C_SAND

# Bottom Cards: Q&A Prep + Presenter Details
card_q = s7.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(4.7), Inches(5.3), Inches(2.0)
)
card_q.fill.solid()
card_q.fill.fore_color.rgb = C_MIDNIGHT
card_q.line.color.rgb = C_SAND
card_q.line.width = Pt(1.5)

tf_q = card_q.text_frame
tf_q.word_wrap = True
tf_q.margin_left = Inches(0.3)
tf_q.margin_right = Inches(0.3)
tf_q.margin_top = Inches(0.25)

pq0 = tf_q.paragraphs[0]
pq0.text = "PREPARED Q&A DEFENSE"
pq0.font.size = Pt(11)
pq0.font.bold = True
pq0.font.color.rgb = C_RUST

pq1 = tf_q.add_paragraph()
pq1.space_before = Pt(6)
pq1.text = "Q: What was the exact visual mistake?"
pq1.font.bold = True
pq1.font.size = Pt(11.5)
pq1.font.color.rgb = C_SAND

pq2 = tf_q.add_paragraph()
pq2.text = "A: Tabular presentation instead of a bivariate scatter plot, combined with survivorship bias from dropping non-damaged flights."
pq2.font.size = Pt(10.5)
pq2.font.color.rgb = C_SAGE

# Presenter Card Bottom Right
card_end = s7.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(4.7), Inches(5.3), Inches(2.0)
)
card_end.fill.solid()
card_end.fill.fore_color.rgb = C_MIDNIGHT
card_end.line.color.rgb = C_SAND
card_end.line.width = Pt(1.5)

tf_end = card_end.text_frame
tf_end.word_wrap = True
tf_end.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_end.margin_left = Inches(0.3)

pe0 = tf_end.paragraphs[0]
pe0.text = "THANK YOU"
pe0.alignment = PP_ALIGN.CENTER
pe0.font.size = Pt(18)
pe0.font.bold = True
pe0.font.color.rgb = C_SAND
pe0.font.name = "Georgia"

pe1 = tf_end.add_paragraph()
pe1.text = "Open for Questions & Discussion"
pe1.alignment = PP_ALIGN.CENTER
pe1.font.size = Pt(12)
pe1.font.color.rgb = C_SAGE

pe2 = tf_end.add_paragraph()
pe2.space_before = Pt(6)
pe2.text = "Kashish Fatima  ·  Roll No: 24L-2605  ·  DS-3001"
pe2.alignment = PP_ALIGN.CENTER
pe2.font.size = Pt(11)
pe2.font.bold = True
pe2.font.color.rgb = C_SAND

# Output
out_path = "d:/github-drive/fast-data-science/dav/Challenger_Data_Viz_Presentation.pptx"
prs.save(out_path)
print("Presentation successfully saved to:", out_path)

