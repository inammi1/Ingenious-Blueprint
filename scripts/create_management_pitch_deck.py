"""Generate the management pitch deck for Ingenious Blueprint."""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = ROOT / "exports"
OUTPUT = EXPORT_DIR / "Ingenious_Blueprint_Management_Pitch.pptx"

PCB_IMAGE = ROOT / "data" / "drawings" / "processed" / "previews" / "15007E_ADB" / "page_001.png"
TITLE_IMAGE = ROOT / "data" / "drawings" / "processed" / "view_snips" / "10003149116_D11_001_CEPS_NSK_A3W3_HEATSINK 1" / "title_block.png"
DMC_IMAGE = ROOT / "data" / "drawings" / "processed" / "view_snips" / "15007E_ADT" / "page_001_DMC2.png"

SLIDE_W = 13.333
SLIDE_H = 7.5

NAVY = "102A43"
INK = "172B3A"
BLUE = "1463FF"
CYAN = "00A7A5"
CORAL = "F05D5E"
AMBER = "F2B134"
GREEN = "2E8B57"
WHITE = "FFFFFF"
MIST = "F2F6F8"
PALE_BLUE = "EAF1FF"
PALE_CYAN = "E7F7F5"
PALE_CORAL = "FDEDEE"
GRAY = "667785"
LIGHT_GRAY = "DCE4E8"
BLACK = "0B151C"

FONT_HEAD = "Aptos Display"
FONT_BODY = "Aptos"

EUR_INR = 110.361
INR_RATE = 3300
EUR_RATE = INR_RATE / EUR_INR
PROJECTS_LOW = 15
PROJECTS_MID = 17.5
PROJECTS_HIGH = 20
REVISIONS_LOW = 8
REVISIONS_MID = 9
REVISIONS_HIGH = 10
HOURS_LOW = 3
HOURS_MID = 3.5
HOURS_HIGH = 4
TIME_REDUCTION = 0.50
REVIEW_FUNCTIONS = 5

REVIEWS_LOW = PROJECTS_LOW * REVISIONS_LOW
REVIEWS_MID = PROJECTS_MID * REVISIONS_MID
REVIEWS_HIGH = PROJECTS_HIGH * REVISIONS_HIGH
QUALITY_HOURS_LOW = REVIEWS_LOW * HOURS_LOW * TIME_REDUCTION
QUALITY_HOURS_MID = REVIEWS_MID * HOURS_MID * TIME_REDUCTION
QUALITY_HOURS_HIGH = REVIEWS_HIGH * HOURS_HIGH * TIME_REDUCTION
QUALITY_INR_LOW = QUALITY_HOURS_LOW * INR_RATE
QUALITY_INR_MID = QUALITY_HOURS_MID * INR_RATE
QUALITY_INR_HIGH = QUALITY_HOURS_HIGH * INR_RATE
TOTAL_HOURS_LOW = QUALITY_HOURS_LOW * REVIEW_FUNCTIONS
TOTAL_HOURS_MID = QUALITY_HOURS_MID * REVIEW_FUNCTIONS
TOTAL_HOURS_HIGH = QUALITY_HOURS_HIGH * REVIEW_FUNCTIONS
TOTAL_INR_LOW = TOTAL_HOURS_LOW * INR_RATE
TOTAL_INR_MID = TOTAL_HOURS_MID * INR_RATE
TOTAL_INR_HIGH = TOTAL_HOURS_HIGH * INR_RATE


def rgb(hex_color):
    return RGBColor.from_string(hex_color)


def set_fill(shape, color, transparency=0):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.fill.transparency = transparency


def set_line(shape, color, width=1):
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(width)


def add_text(slide, text, x, y, w, h, size=18, color=INK, bold=False,
             font=FONT_BODY, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             margin=0.03, fit=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    if fit:
        frame.fit_text(font_family=font, max_size=size)
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    return box


def add_rich_text(slide, segments, x, y, w, h, size=18, align=PP_ALIGN.LEFT,
                  valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0.03)
    frame.margin_top = frame.margin_bottom = Inches(0.03)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    for text, color, bold in segments:
        run = paragraph.add_run()
        run.text = text
        run.font.name = FONT_BODY
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return box


def add_rect(slide, x, y, w, h, fill=WHITE, line=LIGHT_GRAY, radius=True):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    set_fill(shape, fill)
    set_line(shape, line, 0.8)
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def add_circle(slide, text, x, y, diameter, fill=BLUE, size=18, color=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(diameter), Inches(diameter))
    set_fill(shape, fill)
    set_line(shape, fill, 0)
    add_text(slide, text, x, y, diameter, diameter, size=size, color=color, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    return shape


def add_chip(slide, text, x, y, w, fill=PALE_BLUE, color=BLUE):
    add_rect(slide, x, y, w, 0.34, fill=fill, line=fill)
    add_text(slide, text.upper(), x + 0.08, y + 0.02, w - 0.16, 0.25, size=9,
             color=color, bold=True, valign=MSO_ANCHOR.MIDDLE)


def add_card(slide, title, body, x, y, w, h, accent=BLUE, number=None, body_size=13):
    add_rect(slide, x, y, w, h, fill=WHITE, line=LIGHT_GRAY)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.07), Inches(h))
    set_fill(bar, accent)
    set_line(bar, accent, 0)
    if number:
        add_circle(slide, str(number), x + 0.22, y + 0.22, 0.43, fill=accent, size=13)
        title_x = x + 0.78
        title_w = w - 1.0
    else:
        title_x = x + 0.25
        title_w = w - 0.5
    add_text(slide, title, title_x, y + 0.2, title_w, 0.36, size=15, color=NAVY, bold=True)
    add_text(slide, body, x + 0.25, y + 0.67, w - 0.5, h - 0.82, size=body_size, color=GRAY)


def add_metric(slide, value, label, x, y, w, accent=BLUE, note=None):
    add_rect(slide, x, y, w, 1.25, fill=WHITE, line=LIGHT_GRAY)
    add_text(slide, value, x + 0.18, y + 0.12, w - 0.36, 0.55, size=27, color=accent, bold=True)
    add_text(slide, label, x + 0.18, y + 0.7, w - 0.36, 0.32, size=11, color=INK, bold=True)
    if note:
        add_text(slide, note, x + 0.18, y + 1.0, w - 0.36, 0.18, size=8, color=GRAY)


def add_header(slide, section, title, subtitle=None, slide_no=None):
    add_chip(slide, section, 0.6, 0.36, max(1.25, len(section) * 0.085 + 0.55), fill=PALE_CYAN, color=CYAN)
    add_text(slide, title, 0.6, 0.84, 12.0, 0.62, size=27, color=NAVY, bold=True, font=FONT_HEAD)
    if subtitle:
        add_text(slide, subtitle, 0.62, 1.48, 11.8, 0.42, size=12, color=GRAY)
    if slide_no is not None:
        add_text(slide, f"{slide_no:02d}", 12.2, 0.4, 0.5, 0.25, size=9, color=GRAY,
                 align=PP_ALIGN.RIGHT)


def add_footer(slide, source=None):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.6), Inches(7.14), Inches(12.73), Inches(7.14))
    set_line(line, LIGHT_GRAY, 0.5)
    add_text(slide, "INTERNAL | AI-assisted outputs require engineering validation", 0.62, 7.18, 5.8, 0.18,
             size=7, color=GRAY)
    if source:
        add_text(slide, source, 6.3, 7.18, 6.4, 0.18, size=7, color=GRAY, align=PP_ALIGN.RIGHT)


def add_bullets(slide, items, x, y, w, h, size=15, color=INK, accent=CYAN, gap=0.42):
    for index, item in enumerate(items):
        yy = y + index * gap
        add_circle(slide, "", x, yy + 0.08, 0.12, fill=accent)
        add_text(slide, item, x + 0.22, yy, w - 0.22, min(gap + 0.12, h), size=size, color=color)


def add_arrow(slide, x1, y1, x2, y2, color=BLUE, width=2):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    set_line(line, color, width)
    triangle = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x2 - 0.09), Inches(y2 - 0.09), Inches(0.18), Inches(0.18))
    triangle.rotation = 90 if x2 >= x1 else 270
    set_fill(triangle, color)
    set_line(triangle, color, 0)


def add_image_crop(slide, image_path, x, y, w, h, border=LIGHT_GRAY):
    with Image.open(image_path) as image:
        iw, ih = image.size
    image_ratio = iw / ih
    box_ratio = w / h
    if image_ratio > box_ratio:
        visible = box_ratio / image_ratio
        crop_left = crop_right = (1 - visible) / 2
        crop_top = crop_bottom = 0
    else:
        visible = image_ratio / box_ratio
        crop_top = crop_bottom = (1 - visible) / 2
        crop_left = crop_right = 0
    picture = slide.shapes.add_picture(str(image_path), Inches(x), Inches(y), Inches(w), Inches(h))
    picture.crop_left = crop_left
    picture.crop_right = crop_right
    picture.crop_top = crop_top
    picture.crop_bottom = crop_bottom
    set_line(picture, border, 0.8)
    return picture


def add_notes(slide, text):
    try:
        slide.notes_slide.notes_text_frame.text = text
    except Exception:
        pass


def add_slide(prs, background=WHITE):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb(background)
    return slide


def slide_cover(prs):
    slide = add_slide(prs, NAVY)
    add_image_crop(slide, PCB_IMAGE, 7.8, 0, 5.533, 7.5, border=NAVY)
    veil = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.8), Inches(0), Inches(5.533), Inches(7.5))
    set_fill(veil, NAVY, 28)
    set_line(veil, NAVY, 0)
    add_chip(slide, "Management pitch | September 2026", 0.72, 0.65, 2.95, fill="183B56", color="8AE1D8")
    add_text(slide, "Ingenious\nBlueprint", 0.72, 1.42, 6.7, 1.45, size=43, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, "Automotive Drawing Intelligence Hub", 0.75, 3.05, 6.3, 0.5, size=21, color="8AE1D8", bold=True)
    add_text(slide, "Turn complex engineering drawings into traceable, review-ready intelligence.",
             0.75, 3.82, 6.3, 1.0, size=23, color=WHITE)
    add_text(slide, "Working POC  •  Human-in-the-loop  •  Built for Quality Development",
             0.75, 5.35, 6.45, 0.35, size=12, color="B8C8D5", bold=True)
    add_text(slide, "Internal idea presentation • From working POC to scalable engineering capability",
             0.75, 6.36, 6.5, 0.48, size=14, color=WHITE, bold=True)
    add_notes(slide, "Open with the business problem, not OCR. Position the project as an internal capability idea grounded in a working POC.")


def slide_executive(prs):
    slide = add_slide(prs)
    add_header(slide, "FUTURE IMPLEMENTATION SCOPE", "From working POC to an engineering intelligence platform",
               "Scale the current evidence-preserving pipeline across drawing families, teams and data sources.", 2)
    scope = [
        ("01", "Extraction maturity", "Learned layout detection, technical symbols, dimensions and GD&T", CORAL),
        ("02", "Revision intelligence", "Semantic revision comparison, changed-critical-feature alerts", AMBER),
        ("03", "Native engineering data", "Gerber, IPC-D-356, BOM, centroid, stack-up and schematic links", BLUE),
        ("04", "Engineering memory", "Searchable project knowledge graph and cross-program reuse", CYAN),
        ("05", "Controlled outputs", "Review packs, checklists, dashboards and template automation", GREEN),
        ("06", "Enterprise scale", "Customer profiles, plant rules, access control and audit trail", NAVY),
    ]
    for index, (num, title, body, color) in enumerate(scope):
        col = index % 3
        row = index // 3
        x = 0.65 + col * 4.08
        y = 2.05 + row * 2.06
        add_card(slide, title, body, x, y, 3.72, 1.72, accent=color, number=num, body_size=11)
    add_rect(slide, 0.65, 6.27, 11.88, 0.4, fill=PALE_CYAN, line=PALE_CYAN)
    add_text(slide, "Guiding principle: automate evidence preparation while retaining accountable engineering review.",
             0.9, 6.37, 11.38, 0.22, size=11, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Future scope is sequenced by accuracy, governance and reusable business value")


def slide_problem(prs):
    slide = add_slide(prs)
    add_header(slide, "MUST INCLUDE", "Problem statement", "Critical engineering knowledge is trapped inside dense, variable drawing formats.", 3)
    add_rect(slide, 0.65, 2.05, 5.5, 4.35, fill=NAVY, line=NAVY)
    add_text(slide, "Today", 0.95, 2.35, 1.2, 0.35, size=14, color="8AE1D8", bold=True)
    add_text(slide, "Engineers repeatedly read the same drawing to answer different questions.",
             0.95, 2.88, 4.8, 1.25, size=28, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, "The source is visual, the decisions are semantic, and the evidence is difficult to reuse.",
             0.95, 4.55, 4.6, 0.9, size=17, color="C8D5DF")
    items = [
        ("Dense notation", "Dimensions, datums, standards, tables and notes compete for attention."),
        ("Template variance", "Supplier and customer layouts move key fields between drawings."),
        ("High consequence", "A missed SC/legal requirement can create rework or a quality escape."),
        ("No durable memory", "Review findings remain in individual spreadsheets, emails or expertise."),
    ]
    for index, (title, body) in enumerate(items):
        y = 2.05 + index * 1.08
        add_circle(slide, str(index + 1), 6.55, y + 0.08, 0.48, fill=[CORAL, AMBER, BLUE, CYAN][index], size=13)
        add_text(slide, title, 7.22, y, 2.2, 0.32, size=15, color=NAVY, bold=True)
        add_text(slide, body, 9.15, y, 3.25, 0.65, size=12, color=GRAY)
    add_footer(slide, "Grounded in four supplier product drawings and three PCB layout PDFs")


def slide_pain(prs):
    slide = add_slide(prs)
    add_header(slide, "MUST INCLUDE", "Current pain points", "Where manual effort and risk accumulate across the review lifecycle.", 4)
    cards = [
        ("01", "Search", "Locate title blocks, revisions, notes and standards across large sheets.", CORAL),
        ("02", "Interpret", "Translate technical notation and customer-specific conventions.", AMBER),
        ("03", "Reconcile", "Cross-check repeated references, mirrored sheets and revisions.", BLUE),
        ("04", "Report", "Re-enter findings into review sheets and controlled templates.", CYAN),
        ("05", "Relearn", "Repeat the work when another function asks a different question.", GREEN),
    ]
    for index, (num, title, body, color) in enumerate(cards):
        x = 0.65 + index * 2.43
        add_rect(slide, x, 2.05, 2.16, 3.82, fill=WHITE, line=LIGHT_GRAY)
        add_text(slide, num, x + 0.22, 2.28, 0.65, 0.34, size=13, color=color, bold=True)
        add_text(slide, title, x + 0.22, 2.88, 1.75, 0.4, size=20, color=NAVY, bold=True)
        add_text(slide, body, x + 0.22, 3.56, 1.72, 1.5, size=13, color=GRAY)
        add_rect(slide, x + 0.22, 5.32, 1.72, 0.1, fill=color, line=color, radius=False)
    add_text(slide, "Result: long lead time + inconsistent evidence + scarce expert capacity consumed by retrieval work",
             0.9, 6.25, 11.55, 0.44, size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_solution(prs):
    slide = add_slide(prs, NAVY)
    add_chip(slide, "PROPOSED AI / GENAI / AGENTIC AI", 0.65, 0.42, 3.15, fill="183B56", color="8AE1D8")
    add_text(slide, "A drawing intelligence co-pilot", 0.65, 1.02, 7.3, 0.65, size=33, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, "It extracts, validates, remembers and prepares evidence. Engineers remain accountable for decisions.",
             0.67, 1.75, 7.1, 0.75, size=16, color="C8D5DF")
    stages = [
        ("1", "Perceive", "OCR + native PDF semantics", CORAL),
        ("2", "Understand", "Engineering entities + rules", AMBER),
        ("3", "Verify", "Cross-sheet checks + confidence", CYAN),
        ("4", "Remember", "Drawing graph + project summary", BLUE),
        ("5", "Act", "Review packs + controlled outputs", GREEN),
    ]
    for index, (num, title, body, color) in enumerate(stages):
        x = 0.7 + index * 2.48
        add_circle(slide, num, x, 3.05, 0.56, fill=color, size=15)
        add_text(slide, title, x, 3.82, 2.02, 0.35, size=16, color=WHITE, bold=True)
        add_text(slide, body, x, 4.32, 1.95, 0.72, size=12, color="B8C8D5")
        if index < len(stages) - 1:
            add_arrow(slide, x + 1.75, 3.33, x + 2.22, 3.33, color="5C7182", width=1.5)
    add_rect(slide, 0.7, 5.6, 11.92, 0.74, fill="183B56", line="2B4C63")
    add_rich_text(slide, [
        ("Agentic loop: ", "8AE1D8", True),
        ("route by document type → select extraction strategy → run checks → escalate uncertainty → package evidence", WHITE, False),
    ], 0.98, 5.82, 11.35, 0.3, size=14, valign=MSO_ANCHOR.MIDDLE)
    add_footer(slide)


def slide_poc(prs):
    slide = add_slide(prs)
    add_header(slide, "POC", "Working proof, not a concept-only proposal", "The workspace already processes real product drawings and PCB layout exports.", 6)
    add_image_crop(slide, PCB_IMAGE, 0.65, 2.05, 5.85, 3.65)
    add_rect(slide, 0.88, 5.1, 2.7, 0.42, fill=NAVY, line=NAVY)
    add_text(slide, "VECTOR PCB EVIDENCE", 1.0, 5.17, 2.42, 0.22, size=9, color=WHITE, bold=True)
    add_metric(slide, "1,049", "unique PCB references", 6.85, 2.05, 2.6, accent=BLUE)
    add_metric(slide, "375", "bottom-side test points", 9.72, 2.05, 2.6, accent=CORAL)
    add_metric(slide, "7 / 8", "layout consistency rules passed", 6.85, 3.58, 2.6, accent=GREEN, note="1 intentionally not evaluable")
    add_metric(slide, "4", "product drawings OCR-processed", 9.72, 3.58, 2.6, accent=AMBER)
    add_rect(slide, 6.85, 5.12, 5.47, 0.72, fill=PALE_CORAL, line=PALE_CORAL)
    add_text(slide, "SC checksum exposed OCR gaps instead of hiding them", 7.1, 5.31, 5.0, 0.3,
             size=14, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Traceability artifacts: raw text • source coordinates • page renders • region crops • JSON graph",
             0.9, 6.3, 11.55, 0.4, size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Workspace outputs: memory/drawing_graph and memory/project_summary")


def slide_architecture(prs):
    slide = add_slide(prs)
    add_header(slide, "HIGH-LEVEL ARCHITECTURE", "Workspace architecture", "A local-first, evidence-preserving design with domain-specific extraction paths.", 7)
    columns = [
        (0.65, 2.08, 2.0, "INPUTS", ["PDF / TIFF", "PCB vector PDF", "Future: CAM / BOM"], CORAL),
        (3.05, 2.08, 2.25, "INGESTION", ["File registry", "Normalize / render", "Domain router"], AMBER),
        (5.7, 2.08, 2.55, "INTELLIGENCE", ["OCR + layout", "Vector semantics", "Rules + GenAI"], BLUE),
        (8.65, 2.08, 1.95, "MEMORY", ["Drawing graph", "Project summary", "Evidence links"], CYAN),
        (11.0, 2.08, 1.65, "OUTPUTS", ["Review pack", "Alerts", "Templates"], GREEN),
    ]
    for x, y, w, title, items, color in columns:
        add_rect(slide, x, y, w, 3.4, fill=WHITE, line=LIGHT_GRAY)
        add_rect(slide, x, y, w, 0.5, fill=color, line=color, radius=False)
        add_text(slide, title, x + 0.12, y + 0.13, w - 0.24, 0.23, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        for index, item in enumerate(items):
            add_rect(slide, x + 0.18, y + 0.83 + index * 0.72, w - 0.36, 0.48, fill=MIST, line=MIST)
            add_text(slide, item, x + 0.25, y + 0.94 + index * 0.72, w - 0.5, 0.23,
                     size=11, color=INK, bold=True, align=PP_ALIGN.CENTER)
    for start, end in [(2.65, 3.05), (5.3, 5.7), (8.25, 8.65), (10.6, 11.0)]:
        add_arrow(slide, start, 3.76, end, 3.76, color=GRAY, width=1.5)
    add_rect(slide, 2.18, 5.86, 8.95, 0.58, fill=NAVY, line=NAVY)
    add_text(slide, "Cross-cutting controls: provenance • confidence • access control • audit trail • human approval",
             2.4, 6.02, 8.5, 0.25, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Architecture reflects current workspace plus explicitly marked future inputs")


def slide_flow(prs):
    slide = add_slide(prs)
    add_header(slide, "PROCESS FLOW", "Working pipeline: from drawing to review decision", "Two extraction modes converge into one evidence and validation layer.", 8)
    add_rect(slide, 0.65, 2.02, 2.05, 0.78, fill=NAVY, line=NAVY)
    add_text(slide, "1  Upload drawing", 0.82, 2.25, 1.72, 0.28, size=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 2.7, 2.41, 3.22, 2.41, color=GRAY)
    add_rect(slide, 3.22, 2.02, 2.15, 0.78, fill=WHITE, line=AMBER)
    add_text(slide, "2  Classify format", 3.4, 2.25, 1.8, 0.28, size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Raster", 2.95, 3.35, 1.0, 0.25, size=11, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Vector", 4.7, 3.35, 1.0, 0.25, size=11, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_arrow(slide, 3.95, 2.8, 3.45, 3.65, color=CORAL)
    add_arrow(slide, 4.65, 2.8, 5.15, 3.65, color=BLUE)
    add_rect(slide, 1.55, 3.72, 3.1, 1.06, fill=PALE_CORAL, line=CORAL)
    add_text(slide, "3A  OCR + region crops", 1.82, 3.94, 2.58, 0.28, size=15, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Product drawings", 1.82, 4.34, 2.58, 0.22, size=10, color=GRAY, align=PP_ALIGN.CENTER)
    add_rect(slide, 4.95, 3.72, 3.1, 1.06, fill=PALE_BLUE, line=BLUE)
    add_text(slide, "3B  Native PDF semantics", 5.2, 3.94, 2.6, 0.28, size=15, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "PCB layouts", 5.2, 4.34, 2.6, 0.22, size=10, color=GRAY, align=PP_ALIGN.CENTER)
    add_arrow(slide, 4.65, 4.25, 8.42, 4.25, color=GRAY)
    add_arrow(slide, 8.05, 4.25, 8.42, 4.25, color=GRAY)
    add_rect(slide, 8.42, 3.72, 2.0, 1.06, fill=PALE_CYAN, line=CYAN)
    add_text(slide, "4  Structure", 8.68, 3.94, 1.48, 0.28, size=15, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Entities + graph", 8.68, 4.34, 1.48, 0.22, size=10, color=GRAY, align=PP_ALIGN.CENTER)
    add_arrow(slide, 10.42, 4.25, 10.83, 4.25, color=GRAY)
    add_rect(slide, 10.83, 3.72, 1.82, 1.06, fill=NAVY, line=NAVY)
    add_text(slide, "5  Validate", 11.04, 3.94, 1.4, 0.28, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Pass / flag / N.E.", 11.04, 4.34, 1.4, 0.22, size=10, color="B8C8D5", align=PP_ALIGN.CENTER)
    add_arrow(slide, 11.75, 4.78, 11.75, 5.36, color=CORAL)
    add_rect(slide, 8.42, 5.42, 4.23, 0.83, fill=WHITE, line=CORAL)
    add_text(slide, "6  Engineer reviews evidence and confirms action", 8.72, 5.69, 3.63, 0.28,
             size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_rect(slide, 0.85, 5.55, 6.55, 0.55, fill=MIST, line=MIST)
    add_text(slide, "Every extracted claim retains source text, page, coordinates or crop evidence.",
             1.08, 5.72, 6.1, 0.24, size=12, color=INK, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_capabilities(prs):
    slide = add_slide(prs)
    add_header(slide, "FEATURES & CAPABILITIES", "What the platform can do", "Current POC capabilities are separated from the production roadmap.", 9)
    current = [
        "Batch PDF/TIFF ingestion",
        "Native vector text + coordinates",
        "OCR with region evidence crops",
        "Title, notes, standards and revision extraction",
        "Reference-designator inventory",
        "SC/S, SC/L, SC/F, IC/P detection",
        "SC printed-summary checksum",
        "Cross-sheet parity and mirror validation",
        "Drawing graph + project summary JSON",
        "Pass / fail / not-evaluable rule model",
    ]
    future = [
        "Learned layout segmentation",
        "Dimension + GD&T symbol understanding",
        "Revision-to-revision semantic comparison",
        "Gerber X2/X3 + IPC-D-356 ingestion",
        "BOM, centroid, stack-up and schematic links",
        "Trace, clearance, impedance and DFT checks",
        "Controlled Word / Excel / PowerPoint outputs",
        "Search and question-answering over drawing memory",
    ]
    add_rect(slide, 0.65, 2.03, 5.9, 4.58, fill=PALE_CYAN, line=CYAN)
    add_chip(slide, "Working now", 0.95, 2.31, 1.45, fill=CYAN, color=WHITE)
    for index, item in enumerate(current):
        col = index // 5
        row = index % 5
        x = 0.98 + col * 2.7
        y = 2.95 + row * 0.62
        add_circle(slide, "✓", x, y, 0.26, fill=GREEN, size=9)
        add_text(slide, item, x + 0.38, y - 0.01, 2.25, 0.42, size=11, color=INK, bold=True)
    add_rect(slide, 6.85, 2.03, 5.8, 4.58, fill=PALE_BLUE, line=BLUE)
    add_chip(slide, "Next scale", 7.15, 2.31, 1.45, fill=BLUE, color=WHITE)
    for index, item in enumerate(future):
        y = 2.95 + index * 0.43
        add_circle(slide, str(index + 1), 7.18, y, 0.25, fill=BLUE, size=8)
        add_text(slide, item, 7.55, y - 0.02, 4.65, 0.34, size=11, color=INK)
    add_footer(slide)


def slide_research(prs):
    slide = add_slide(prs, NAVY)
    add_chip(slide, "RESEARCH FED TO THE WORKSPACE", 0.65, 0.42, 2.75, fill="183B56", color="8AE1D8")
    add_text(slide, "Domain knowledge is part of the system design", 0.65, 1.02, 10.6, 0.62, size=31, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, "Research artifacts define what can be observed, inferred, validated, or deferred.",
             0.67, 1.72, 8.5, 0.46, size=15, color="C8D5DF")
    topics = [
        ("Automotive drawing semantics", "Title blocks, revisions, materials, views, datums, DMC and connector data", CORAL),
        ("Special characteristics", "SC/S safety • SC/L legal • SC/F functional • IC/P inspection", AMBER),
        ("Standards map", "ISO 8015/14405/11469/8062 • VDA 19 • REACH/ELV/IMDS • HN norms", BLUE),
        ("PCB layout intelligence", "Layer/side taxonomy, mirror states, reference parity, PDF-checkable rules", CYAN),
        ("CAM readiness", "Gerber X2/X3, IPC-D-356, BOM, centroid, stack-up and 12 deeper rules", GREEN),
        ("Evidence policy", "Observed in drawing ≠ applicable standard ≠ verified compliance", CORAL),
    ]
    for index, (title, body, color) in enumerate(topics):
        col = index % 3
        row = index // 3
        x = 0.65 + col * 4.15
        y = 2.55 + row * 1.78
        add_rect(slide, x, y, 3.75, 1.43, fill="183B56", line="2B4C63")
        add_rect(slide, x, y, 0.08, 1.43, fill=color, line=color, radius=False)
        add_text(slide, title, x + 0.27, y + 0.21, 3.2, 0.36, size=14, color=WHITE, bold=True)
        add_text(slide, body, x + 0.27, y + 0.67, 3.18, 0.55, size=11, color="B8C8D5")
    add_text(slide, "Machine-readable schemas + research guides + tested extraction code + persistent drawing memory",
             0.85, 6.36, 11.6, 0.38, size=14, color="8AE1D8", bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Sources include direct review of workspace drawings and standards-oriented research")


def slide_use_cases(prs):
    slide = add_slide(prs)
    add_header(slide, "CROSS-FUNCTIONAL IMPACT", "One drawing memory, many use cases", "The same traceable extraction serves each function without repeating the full review.", 11)
    teams = [
        ("Quality Development", "SC checksum • standards checklist • review evidence", "1.5–2 h saved", CORAL),
        ("Design Engineering", "Datum/GD&T retrieval • change impact • design review", "1.5–2 h saved", BLUE),
        ("Supplier Quality", "Supplier drawing triage • PPAP/ISIR evidence readiness", "1.5–2 h saved", AMBER),
        ("Manufacturing", "Process notes • critical feature handoff • DFM context", "1.5–2 h saved", GREEN),
        ("Document Control", "Metadata • revision • certification indexing", "1.5–2 h saved", CYAN),
        ("PCB / Electronics", "Layer parity • reference inventory • future DFT/CAM checks", "Expansion", NAVY),
    ]
    for index, (team, uses, saving, color) in enumerate(teams):
        col = index % 3
        row = index // 3
        x = 0.65 + col * 4.08
        y = 2.06 + row * 2.18
        add_card(slide, team, uses, x, y, 3.72, 1.82, accent=color, body_size=12)
        add_chip(slide, saving, x + 2.34, y + 1.31, 1.12, fill=color, color=WHITE)
    add_footer(slide, "Savings labels are planning assumptions to validate during pilot")


def slide_canvas(prs):
    slide = add_slide(prs)
    add_header(slide, "AI BUSINESS CANVAS", "How the idea creates and protects value", slide_no=12)
    cells = [
        (0.65, 1.82, 3.83, 1.34, "Users & jobs", "Quality leads need faster, evidence-backed drawing reviews.", CORAL),
        (4.74, 1.82, 3.83, 1.34, "Value proposition", "Reusable drawing intelligence with source traceability.", BLUE),
        (8.83, 1.82, 3.83, 1.34, "Success metrics", "Hours/review • recall of critical items • adoption • rework avoided", CYAN),
        (0.65, 3.4, 3.83, 1.34, "Data", "Proprietary PDF/TIFF, vector PDFs, future CAM/BOM/netlist.", AMBER),
        (4.74, 3.4, 3.83, 1.34, "AI + rules", "OCR, layout analysis, GenAI extraction, deterministic checks.", GREEN),
        (8.83, 3.4, 3.83, 1.34, "Human role", "Validate critical flags, resolve ambiguity, approve release.", CORAL),
        (0.65, 4.98, 3.83, 1.34, "Delivery", "Local workspace → controlled pilot → internal service/API.", BLUE),
        (4.74, 4.98, 3.83, 1.34, "Governance", "RBAC, provenance, retention, versioned rules, audit log.", NAVY),
        (8.83, 4.98, 3.83, 1.34, "Scale advantage", "Customer profiles + shared schemas + persistent knowledge graph.", CYAN),
    ]
    for x, y, w, h, title, body, color in cells:
        add_rect(slide, x, y, w, h, fill=WHITE, line=LIGHT_GRAY)
        add_rect(slide, x, y, w, 0.08, fill=color, line=color, radius=False)
        add_text(slide, title, x + 0.23, y + 0.22, w - 0.46, 0.3, size=14, color=NAVY, bold=True)
        add_text(slide, body, x + 0.23, y + 0.63, w - 0.46, 0.48, size=11, color=GRAY)
    add_footer(slide)


def slide_quality_savings(prs):
    slide = add_slide(prs)
    add_header(slide, "EXPECTED BUSINESS IMPACT", "Quality Development: annual savings range", "15–20 projects × 8–10 drawing revisions × 3–4 review hours; 50% assisted-review reduction.", 13)
    add_rect(slide, 0.65, 2.04, 4.25, 3.95, fill=NAVY, line=NAVY)
    add_text(slide, "MIDPOINT ANNUAL POTENTIAL", 0.98, 2.37, 2.8, 0.3, size=11, color="8AE1D8", bold=True)
    add_text(slide, f"₹{QUALITY_INR_MID / 1_000_000:.2f}M", 0.98, 2.95, 3.25, 0.68, size=37, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, f"€{QUALITY_INR_MID / EUR_INR:,.0f}", 0.98, 3.72, 2.6, 0.42, size=20, color="8AE1D8", bold=True)
    add_text(slide, f"{QUALITY_HOURS_MID:,.0f} quality hours released", 0.98, 4.54, 3.2, 0.38, size=17, color=WHITE, bold=True)
    add_text(slide, "50% less review effort • up to 2× review throughput", 0.98, 5.08, 3.2, 0.5, size=12, color="C8D5DF")
    assumptions = [
        ("Annual workload", "120–200 revision reviews"),
        ("Current effort", "3–4 h per review"),
        ("Assisted effort", "1.5–2 h saved (50%)"),
        ("Quality rate", "₹3,300/h = €29.90/h"),
    ]
    for index, (label, value) in enumerate(assumptions):
        y = 2.12 + index * 0.84
        add_text(slide, label.upper(), 5.35, y, 1.55, 0.24, size=9, color=GRAY, bold=True)
        add_text(slide, value, 6.92, y - 0.04, 2.2, 0.34, size=15, color=NAVY, bold=True)
    add_rect(slide, 9.52, 2.06, 2.78, 3.34, fill=PALE_CYAN, line=CYAN)
    add_text(slide, "Calculation", 9.84, 2.38, 2.14, 0.32, size=15, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "157.5 reviews", 9.7, 3.02, 2.42, 0.42, size=20, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "× 1.75 h saved", 9.7, 3.49, 2.42, 0.3, size=13, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(slide, "× ₹3,300 / €29.90", 9.7, 3.94, 2.42, 0.3, size=12, color=GRAY, align=PP_ALIGN.CENTER)
    add_text(slide, f"₹{QUALITY_INR_MID / 1_000_000:.2f}M / €{QUALITY_INR_MID / EUR_INR:,.0f}", 9.65, 4.58, 2.52, 0.4, size=15, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_rect(slide, 5.35, 5.73, 6.95, 0.6, fill=MIST, line=MIST)
    add_text(slide, f"Range: {QUALITY_HOURS_LOW:,.0f}–{QUALITY_HOURS_HIGH:,.0f} h | ₹{QUALITY_INR_LOW / 1_000_000:.2f}M–₹{QUALITY_INR_HIGH / 1_000_000:.2f}M | €{QUALITY_INR_LOW / EUR_INR:,.0f}–€{QUALITY_INR_HIGH / EUR_INR:,.0f}",
             5.62, 5.92, 6.42, 0.25, size=12, color=INK, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "FX: ECB 31 Aug 2026, €1 = ₹110.361 | Labor-value potential, not booked savings")


def slide_cross_savings(prs):
    slide = add_slide(prs)
    add_header(slide, "EXPECTED BUSINESS IMPACT", "Cross-functional project scope: shared evidence multiplies efficiency", "Illustrative scope: Quality + Design + Supplier Quality + Manufacturing + Document Control.", 14)
    team_data = [
        ("Quality Development", QUALITY_HOURS_MID, QUALITY_INR_MID, CORAL),
        ("Design Engineering", QUALITY_HOURS_MID, QUALITY_INR_MID, BLUE),
        ("Supplier Quality", QUALITY_HOURS_MID, QUALITY_INR_MID, AMBER),
        ("Manufacturing", QUALITY_HOURS_MID, QUALITY_INR_MID, GREEN),
        ("Document Control", QUALITY_HOURS_MID, QUALITY_INR_MID, CYAN),
    ]
    max_hours = QUALITY_HOURS_MID
    for index, (team, hours, value, color) in enumerate(team_data):
        y = 2.08 + index * 0.72
        add_text(slide, team, 0.72, y + 0.09, 2.2, 0.25, size=12, color=INK, bold=True)
        add_rect(slide, 3.0, y, 4.3, 0.45, fill=MIST, line=MIST)
        add_rect(slide, 3.0, y, 4.3 * hours / max_hours, 0.45, fill=color, line=color, radius=False)
        add_text(slide, f"{hours:,.0f} h", 7.35, y + 0.07, 0.85, 0.25, size=11, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)
        add_text(slide, f"₹{value / 1_000_000:.2f}M / €{value / EUR_INR:,.0f}", 8.32, y + 0.07, 1.65, 0.25, size=10, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)
    add_rect(slide, 10.15, 2.04, 2.35, 3.75, fill=NAVY, line=NAVY)
    add_text(slide, "TOTAL", 10.45, 2.4, 1.75, 0.3, size=11, color="8AE1D8", bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, f"{TOTAL_HOURS_MID:,.0f} h", 10.38, 3.06, 1.9, 0.48, size=27, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, f"₹{TOTAL_INR_MID / 1_000_000:.2f}M", 10.38, 3.84, 1.9, 0.48, size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, f"€{TOTAL_INR_MID / EUR_INR:,.0f}", 10.38, 4.54, 1.9, 0.38, size=17, color="8AE1D8", bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "50% effort reduction", 10.38, 5.12, 1.9, 0.28, size=11, color="C8D5DF", align=PP_ALIGN.CENTER)
    add_rect(slide, 0.72, 6.02, 8.98, 0.48, fill=PALE_BLUE, line=PALE_BLUE)
    add_text(slide, f"Overall range: {TOTAL_HOURS_LOW:,.0f}–{TOTAL_HOURS_HIGH:,.0f} h | ₹{TOTAL_INR_LOW / 1_000_000:.2f}M–₹{TOTAL_INR_HIGH / 1_000_000:.2f}M | €{TOTAL_INR_LOW / EUR_INR:,.0f}–€{TOTAL_INR_HIGH / EUR_INR:,.0f}",
             0.95, 6.15, 8.5, 0.22, size=11, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Cross-functional values use the Quality rate as a transparent proxy; replace with team-specific rates when available")


def slide_feasibility(prs):
    slide = add_slide(prs)
    add_header(slide, "FEASIBILITY & SCALABILITY", "How the idea can progress from POC to broader use", slide_no=15)
    dimensions = [
        ("Data availability", "GREEN", "7 real source files; OCR, vector text, crops and JSON evidence already generated.", GREEN),
        ("Technical feasibility", "GREEN", "Two extraction paths run locally; tests and deterministic checks are in place.", GREEN),
        ("Accuracy maturity", "AMBER", "SC checksum correctly exposes missed OCR callouts; learned layout detection is next.", AMBER),
        ("Organizational fit", "AMBER", "A focused evaluation needs reviewers, baselines and acceptance thresholds.", AMBER),
        ("Scale path", "GREEN", "Schemas, batch processing and domain routing support more plants and drawing families.", GREEN),
    ]
    for index, (title, status, body, color) in enumerate(dimensions):
        y = 1.86 + index * 0.92
        add_rect(slide, 0.68, y, 11.9, 0.7, fill=WHITE, line=LIGHT_GRAY)
        add_circle(slide, "", 0.94, y + 0.2, 0.28, fill=color)
        add_text(slide, title, 1.42, y + 0.15, 2.25, 0.3, size=14, color=NAVY, bold=True)
        add_chip(slide, status, 3.72, y + 0.18, 0.86, fill=color, color=WHITE)
        add_text(slide, body, 4.82, y + 0.13, 7.38, 0.38, size=11, color=GRAY)
    add_rect(slide, 0.68, 6.55, 11.9, 0.36, fill=NAVY, line=NAVY)
    add_text(slide, "Scale by drawing family first; expand only after measured recall and review-time gates pass.",
             0.92, 6.62, 11.4, 0.2, size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_risk(prs):
    slide = add_slide(prs)
    add_header(slide, "RISKS & RESPONSIBLE AI", "Designed for engineering trust, not autonomous sign-off", slide_no=16)
    risks = [
        ("Missed critical callout", "High", "Confidence thresholds + checksum + mandatory human review", CORAL),
        ("False compliance claim", "High", "Separate observed standards from applicable requirements", CORAL),
        ("Proprietary data exposure", "High", "Local-first processing, access control, retention policy", CORAL),
        ("Template drift", "Medium", "Customer profiles, drift tests, fallback extraction path", AMBER),
        ("Automation bias", "Medium", "Show source evidence and unresolved/not-evaluable status", AMBER),
        ("Version/rule drift", "Medium", "Versioned schemas, rules and approval audit trail", AMBER),
    ]
    add_text(slide, "Risk", 0.82, 1.88, 2.4, 0.25, size=10, color=GRAY, bold=True)
    add_text(slide, "Level", 4.03, 1.88, 0.8, 0.25, size=10, color=GRAY, bold=True)
    add_text(slide, "Control", 5.22, 1.88, 6.1, 0.25, size=10, color=GRAY, bold=True)
    for index, (risk, level, control, color) in enumerate(risks):
        y = 2.25 + index * 0.67
        add_rect(slide, 0.68, y, 11.9, 0.52, fill=WHITE if index % 2 == 0 else MIST, line=LIGHT_GRAY)
        add_text(slide, risk, 0.86, y + 0.12, 2.92, 0.25, size=12, color=INK, bold=True)
        add_chip(slide, level, 3.92, y + 0.09, 0.82, fill=color, color=WHITE)
        add_text(slide, control, 5.15, y + 0.1, 6.98, 0.27, size=11, color=GRAY)
    add_rect(slide, 0.68, 6.47, 11.9, 0.38, fill=PALE_CYAN, line=PALE_CYAN)
    add_text(slide, "Core policy: AI recommends and organizes evidence; accountable engineers validate conclusions.",
             0.95, 6.56, 11.35, 0.22, size=12, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_roadmap(prs):
    slide = add_slide(prs, NAVY)
    add_chip(slide, "IMPLEMENTATION ROADMAP", 0.65, 0.42, 2.15, fill="183B56", color="8AE1D8")
    add_text(slide, "12 weeks to measure readiness and value", 0.65, 1.02, 10.2, 0.62, size=31, color=WHITE, bold=True, font=FONT_HEAD)
    phases = [
        ("01", "Baseline", "Weeks 1–2", "Select drawing families\nMeasure current touch time\nDefine recall thresholds", CORAL),
        ("02", "Harden", "Weeks 3–5", "Learned region detection\nSC/GD&T test set\nRole-based evidence review", AMBER),
        ("03", "Pilot", "Weeks 6–9", "50–100 live drawings\nQuality + four functions\nCapture false positives/misses", BLUE),
        ("04", "Evaluate", "Weeks 10–12", "Validate benefits\nSecurity/governance review\nDocument scale readiness", CYAN),
    ]
    for index, (num, title, weeks, body, color) in enumerate(phases):
        x = 0.65 + index * 3.12
        add_rect(slide, x, 2.25, 2.75, 3.4, fill="183B56", line="2B4C63")
        add_circle(slide, num, x + 0.23, 2.52, 0.53, fill=color, size=13)
        add_text(slide, title, x + 0.92, 2.48, 1.5, 0.36, size=18, color=WHITE, bold=True)
        add_text(slide, weeks, x + 0.25, 3.25, 2.15, 0.28, size=12, color="8AE1D8", bold=True)
        add_text(slide, body, x + 0.25, 3.83, 2.15, 1.15, size=12, color="C8D5DF")
        if index < len(phases) - 1:
            add_arrow(slide, x + 2.75, 3.95, x + 3.03, 3.95, color="5C7182", width=1.5)
    add_rect(slide, 0.65, 6.12, 12.0, 0.48, fill="183B56", line="2B4C63")
    add_text(slide, "Exit gates: ≥95% recall on agreed critical classes • ≥50% median Quality touch-time reduction • zero untraceable claims",
             0.92, 6.25, 11.45, 0.23, size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_journey(prs):
    slide = add_slide(prs)
    add_header(slide, "IDEATION JOURNEY + AI PROMPT LOG", "From broad idea to falsifiable engineering checks", "The AI workflow was iterative, evidence-led and corrected by real drawings.", 18)
    steps = [
        ("Frame", "Define automotive drawing intelligence, users and boundaries."),
        ("Ground", "Inspect four real supplier drawings; derive schema and terminology."),
        ("Prototype", "Build OCR extraction, crops, standards detection and graph output."),
        ("Pivot", "Detect vector PCB PDFs; prefer native coordinates over OCR."),
        ("Validate", "Add exact cross-sheet rules and explicit not-evaluable status."),
        ("Learn", "Use printed SC totals as checksum; expose OCR recall gaps."),
    ]
    for index, (title, body) in enumerate(steps):
        x = 0.7 + index * 2.06
        color = [CORAL, AMBER, BLUE, CYAN, GREEN, CORAL][index]
        add_circle(slide, str(index + 1), x, 2.12, 0.48, fill=color, size=12)
        if index < len(steps) - 1:
            add_arrow(slide, x + 0.48, 2.36, x + 1.65, 2.36, color=LIGHT_GRAY, width=2)
        add_text(slide, title, x, 2.86, 1.66, 0.34, size=15, color=NAVY, bold=True)
        add_text(slide, body, x, 3.36, 1.72, 1.08, size=11, color=GRAY)
    add_rect(slide, 0.7, 4.96, 11.9, 1.26, fill=NAVY, line=NAVY)
    add_text(slide, "Representative prompt log", 0.98, 5.19, 2.15, 0.28, size=12, color="8AE1D8", bold=True)
    add_text(slide, "“Extract labels and revision text from vector layers”  →  “Separate observed standards from applicable standards”  →  “Validate SC counts against the drawing summary”",
             3.18, 5.13, 8.98, 0.7, size=13, color=WHITE)
    add_footer(slide, "Prompt log is summarized; source files and generated evidence remain in the workspace")


def slide_evaluation(prs):
    slide = add_slide(prs)
    add_header(slide, "RELEVANT CRITERIA", "How the idea satisfies the relevant criteria", "Each criterion is linked to a concrete capability, result or implementation path.", 19)
    rows = [
        ("Business Value", 25, f"₹{TOTAL_INR_MID / 1_000_000:.2f}M / €{TOTAL_INR_MID / EUR_INR:,.0f} midpoint cross-functional potential", GREEN),
        ("Innovation & Creativity", 20, "Hybrid OCR + vector semantics + engineering memory", BLUE),
        ("AI Relevance", 15, "Agentic routing, GenAI extraction, deterministic validation", CYAN),
        ("Feasibility & Scalability", 15, "Working local POC, schemas, tests, 12-week pilot", AMBER),
        ("POC", 10, "7 files, 15 PCB pages, persisted evidence and graph outputs", CORAL),
        ("Presentation & Storytelling", 10, "Problem → proof → value → governance → future scope", BLUE),
        ("Responsible AI", 5, "Human validation, provenance, privacy, not-evaluable status", GREEN),
    ]
    for index, (criterion, weight, proof, color) in enumerate(rows):
        y = 1.84 + index * 0.67
        add_rect(slide, 0.68, y, 11.9, 0.52, fill=WHITE if index % 2 == 0 else MIST, line=LIGHT_GRAY)
        add_text(slide, criterion, 0.9, y + 0.11, 2.45, 0.25, size=12, color=NAVY, bold=True)
        add_chip(slide, f"{weight}%", 3.48, y + 0.09, 0.72, fill=color, color=WHITE)
        add_text(slide, proof, 4.53, y + 0.09, 7.55, 0.28, size=11, color=GRAY)
    add_rect(slide, 0.68, 6.61, 11.9, 0.3, fill=NAVY, line=NAVY)
    add_text(slide, "BONUS: cross-functional reuse • employee experience • novel validation loop • less repeat review/rework",
             0.92, 6.65, 11.4, 0.18, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide)


def slide_close(prs):
    slide = add_slide(prs, NAVY)
    add_text(slide, "The idea in one view", 0.72, 0.72, 2.5, 0.34, size=14, color="8AE1D8", bold=True)
    add_text(slide, "Engineering drawings,\nmade reusable.", 0.72, 1.35, 6.3, 1.38, size=40, color=WHITE, bold=True, font=FONT_HEAD)
    add_text(slide, "A traceable AI co-pilot for faster, more consistent cross-functional review.",
             0.75, 3.12, 6.3, 0.72, size=20, color="C8D5DF")
    highlights = [
        "Working OCR and vector-PDF proof of concept",
        "Persistent engineering memory with source evidence",
        "Quality-first validation and responsible AI controls",
        "Clear expansion path across functions and data sources",
    ]
    add_bullets(slide, highlights, 0.78, 4.08, 5.9, 1.8, size=14, color=WHITE, accent=CORAL, gap=0.48)
    add_rect(slide, 7.55, 0.82, 5.05, 5.72, fill="183B56", line="2B4C63")
    add_text(slide, "Base-case upside", 7.95, 1.25, 4.25, 0.35, size=14, color="8AE1D8", bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, f"₹{TOTAL_INR_MID / 1_000_000:.2f}M", 7.95, 2.05, 4.25, 0.78, size=43, color=WHITE, bold=True, font=FONT_HEAD, align=PP_ALIGN.CENTER)
    add_text(slide, f"€{TOTAL_INR_MID / EUR_INR:,.0f} / year", 7.95, 2.91, 4.25, 0.4, size=18, color="8AE1D8", bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, f"{TOTAL_HOURS_MID:,.0f} hours returned to engineering work", 8.2, 3.73, 3.75, 0.6, size=20, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_rect(slide, 8.17, 4.83, 3.8, 0.72, fill=CORAL, line=CORAL)
    add_text(slide, "MIDPOINT ANNUAL POTENTIAL", 8.39, 5.05, 3.35, 0.29, size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "Ingenious Blueprint | Automotive Drawing Intelligence Hub", 0.75, 6.82, 6.4, 0.27, size=10, color="8AE1D8", bold=True)
    add_text(slide, "Internal management pitch • September 2026", 7.42, 6.82, 5.1, 0.27, size=9, color="B8C8D5", align=PP_ALIGN.RIGHT)
    add_notes(slide, "Close by reinforcing the idea: reusable drawing intelligence, measurable efficiency and accountable engineering validation.")


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    prs.core_properties.title = "Ingenious Blueprint | Automotive Drawing Intelligence Hub"
    prs.core_properties.subject = "Internal idea pitch for AI-assisted engineering drawing intelligence"
    prs.core_properties.author = "Ingenious Blueprint project"
    prs.core_properties.keywords = "automotive, drawing intelligence, AI, quality, engineering, POC"

    slide_cover(prs)
    slide_executive(prs)
    slide_problem(prs)
    slide_pain(prs)
    slide_solution(prs)
    slide_poc(prs)
    slide_architecture(prs)
    slide_flow(prs)
    slide_capabilities(prs)
    slide_research(prs)
    slide_use_cases(prs)
    slide_canvas(prs)
    slide_quality_savings(prs)
    slide_cross_savings(prs)
    slide_feasibility(prs)
    slide_risk(prs)
    slide_roadmap(prs)
    slide_journey(prs)
    slide_evaluation(prs)
    slide_close(prs)

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build_deck()
    print(f"Created {path}")
    print(f"Slides: 20")
    print(f"Quality midpoint: INR {QUALITY_INR_MID:,.0f} / EUR {QUALITY_INR_MID / EUR_INR:,.0f}")
    print(f"Cross-functional midpoint: INR {TOTAL_INR_MID:,.0f} / EUR {TOTAL_INR_MID / EUR_INR:,.0f}")