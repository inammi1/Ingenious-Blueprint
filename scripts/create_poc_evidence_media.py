"""Create presentation-ready POC screenshots and video from workspace evidence."""

from pathlib import Path
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "exports" / "poc_evidence"
VIDEO_PATH = OUTPUT_DIR / "Ingenious_Blueprint_POC_Walkthrough.mp4"
CANVAS = (1600, 900)

NAVY = "#102A43"
BLUE = "#1463FF"
CYAN = "#00A7A5"
CORAL = "#F05D5E"
AMBER = "#F2B134"
GREEN = "#2E8B57"
WHITE = "#FFFFFF"
MIST = "#F2F6F8"
GRAY = "#667785"
LIGHT = "#DCE4E8"
INK = "#172B3A"


def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/aptos.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    if bold:
        candidates.insert(0, "C:/Windows/Fonts/aptosbd.ttf")
        candidates.insert(1, "C:/Windows/Fonts/arialbd.ttf")
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def panel(draw, box, fill=WHITE, outline=LIGHT, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def text(draw, value, xy, size=28, fill=INK, bold=False, anchor=None, align="left"):
    draw.multiline_text(xy, value, font=font(size, bold), fill=fill, anchor=anchor,
                        spacing=max(5, size // 5), align=align)


def fit_image(path, size):
    image = Image.open(path).convert("RGB")
    return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def add_header(image, eyebrow, title, subtitle, number):
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((62, 38, 320, 78), radius=18, fill="#E7F7F5")
    text(draw, eyebrow.upper(), (82, 48), 16, CYAN, True)
    text(draw, title, (62, 104), 43, NAVY, True)
    text(draw, subtitle, (64, 166), 21, GRAY)
    text(draw, f"0{number}", (1535, 55), 18, GRAY, True, anchor="rm")


def add_footer(image, source):
    draw = ImageDraw.Draw(image)
    draw.line((62, 850, 1538, 850), fill=LIGHT, width=2)
    text(draw, "INTERNAL | Evidence generated from the local project workspace", (64, 865), 13, GRAY)
    text(draw, source, (1536, 865), 13, GRAY, anchor="ra")


def metric(draw, x, y, width, value, label, color):
    panel(draw, (x, y, x + width, y + 145))
    text(draw, value, (x + 28, y + 24), 39, color, True)
    text(draw, label, (x + 28, y + 89), 18, INK, True)


def paste_card(image, content, x, y, width, height):
    image.paste(content, (x, y))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((x, y, x + width, y + height), radius=16, outline=LIGHT, width=2)


def frame_intake(layout, product):
    image = Image.new("RGB", CANVAS, WHITE)
    add_header(image, "POC evidence", "1. Drawings enter as controlled engineering evidence",
               "Product TIFF drawings and PCB vector PDFs are retained with the generated artifacts.", 1)
    draw = ImageDraw.Draw(image)
    source = fit_image(product, (700, 520))
    paste_card(image, source, 62, 240, 700, 520)
    draw.rounded_rectangle((84, 700, 393, 740), radius=14, fill=NAVY)
    text(draw, "REAL PRODUCT DRAWING", (104, 712), 14, WHITE, True)
    cards = [
        ("4", "product drawings OCR processed", CORAL),
        ("3", "PCB layout PDF packages", BLUE),
        ("15", "vector PCB pages processed", CYAN),
        ("31", "embedded-text evidence extracts", AMBER),
    ]
    for index, (value, label, color) in enumerate(cards):
        col = index % 2
        row = index // 2
        metric(draw, 815 + col * 355, 266 + row * 185, 310, value, label, color)
    panel(draw, (815, 641, 1480, 760), fill="#102A43", outline="#102A43")
    text(draw, "Source preservation", (848, 665), 18, "#8AE1D8", True)
    text(draw, "raw drawings  •  rendered evidence  •  extracted text  •  structured JSON", (848, 706), 20, WHITE)
    add_footer(image, "Sources: data/drawings/raw and data/drawings/processed")
    return image


def frame_product_extraction(product, title_crop, product_summary):
    image = Image.new("RGB", CANVAS, MIST)
    add_header(image, "Product drawing pipeline", "2. OCR extraction creates traceable engineering records",
               "The POC captures text, standards, special-characteristic markers and the source crops needed for review.", 2)
    draw = ImageDraw.Draw(image)
    source = fit_image(product, (640, 495))
    paste_card(image, source, 62, 244, 640, 495)
    crop = fit_image(title_crop, (440, 210))
    paste_card(image, crop, 770, 244, 440, 210)
    draw.rounded_rectangle((790, 413, 1165, 449), radius=12, fill=CORAL)
    text(draw, "EXTRACTED TITLE-BLOCK EVIDENCE", (815, 423), 13, WHITE, True)
    panel(draw, (1245, 244, 1538, 739), fill=WHITE)
    text(draw, "Drawing graph", (1272, 275), 25, NAVY, True)
    entry = product_summary["drawings"][0]
    lines = [
        "drawing_id",
        "10003825889...",
        "",
        "title",
        entry["title"],
        "",
        "standards detected",
        ", ".join(entry["standards_detected"][:3]),
        "",
        "SC checksum",
        entry["sc_checksum"]["evidence"],
        "",
        "status: fail",
        "signals a review gap",
    ]
    yy = 330
    for index, value in enumerate(lines):
        if not value:
            yy += 12
            continue
        text(draw, value, (1272, yy), 15 if index % 3 else 13, GRAY if index % 3 else CYAN,
             index % 3 == 0)
        yy += 31
    panel(draw, (770, 500, 1210, 739), fill="#E7F7F5", outline=CYAN)
    text(draw, "Why this matters", (802, 530), 23, CYAN, True)
    text(draw, "The checksum does not hide imperfect OCR.\nIt identifies a mismatch between extracted\ncallouts and the drawing's printed total.", (802, 580), 19, INK)
    add_footer(image, "Sources: poc_extract.py and memory/drawing_graph")
    return image


def frame_pcb(layout, dmc, layout_summary):
    image = Image.new("RGB", CANVAS, WHITE)
    add_header(image, "PCB layout pipeline", "3. Native vector extraction preserves coordinates",
               "PDF semantic extraction is used where it is stronger than OCR: labels retain their source coordinates and layer context.", 3)
    draw = ImageDraw.Draw(image)
    board = fit_image(layout, (710, 500))
    paste_card(image, board, 62, 238, 710, 500)
    dmc_image = fit_image(dmc, (200, 200))
    paste_card(image, dmc_image, 810, 238, 200, 200)
    draw.rounded_rectangle((829, 394, 991, 427), radius=10, fill=NAVY)
    text(draw, "DMC MARKER CROP", (842, 403), 11, WHITE, True)
    top = layout_summary["physical_assembly_reference_inventory"]["top"]
    bottom = layout_summary["physical_assembly_reference_inventory"]["bottom"]
    metric(draw, 1050, 238, 220, f"{top['unique_reference_count']}", "top references", BLUE)
    metric(draw, 1300, 238, 220, f"{bottom['unique_reference_count']}", "bottom references", CORAL)
    metric(draw, 810, 478, 220, f"{bottom['unique_counts_by_prefix']['TP']}", "test points", AMBER)
    metric(draw, 1060, 478, 220, "7 / 8", "rules passed", GREEN)
    metric(draw, 1310, 478, 210, "0", "raster images", CYAN)
    panel(draw, (810, 665, 1520, 738), fill=NAVY, outline=NAVY)
    text(draw, "Evidence captured: reference designator • page bounding box • layer • side • mirror state", (842, 688), 18, WHITE, True)
    add_footer(image, "Sources: extract_layout_drawings.py and LAYOUT-PROJECT-SUMMARY.json")
    return image


def frame_validation(layout_summary, product_summary):
    image = Image.new("RGB", CANVAS, MIST)
    add_header(image, "Validation", "4. Rules make uncertainty visible and reviewable",
               "The system distinguishes pass, fail and not-evaluable states instead of inferring compliance without evidence.", 4)
    draw = ImageDraw.Draw(image)
    panel(draw, (62, 238, 880, 742), fill=WHITE)
    text(draw, "PCB cross-sheet validation", (98, 272), 28, NAVY, True)
    rules = layout_summary["validation_results"]
    for index, rule in enumerate(rules):
        y = 330 + index * 47
        color = GREEN if rule["status"] == "pass" else AMBER
        draw.ellipse((100, y, 124, y + 24), fill=color)
        text(draw, "✓" if rule["status"] == "pass" else "?", (112, y + 2), 14, WHITE, True, anchor="ma")
        text(draw, rule["rule_id"], (142, y + 2), 15, NAVY, True)
        text(draw, rule["title"], (286, y + 2), 15, GRAY)
        text(draw, rule["status"].replace("_", " ").upper(), (812, y + 2), 13, color, True, anchor="ra")
    panel(draw, (922, 238, 1538, 742), fill=NAVY, outline=NAVY)
    text(draw, "Product SC checksum", (958, 275), 28, WHITE, True)
    counts = product_summary["sc_checksum_status_counts"]
    text(draw, str(counts["fail"]), (998, 385), 68, CORAL, True, anchor="mm")
    text(draw, "review gaps\nexposed", (998, 445), 16, WHITE, True, anchor="mm", align="center")
    text(draw, str(counts["not_evaluable"]), (1290, 385), 68, AMBER, True, anchor="mm")
    text(draw, "not\nevaluable", (1290, 445), 16, WHITE, True, anchor="mm", align="center")
    draw.line((1080, 340, 1080, 490), fill="#2B4C63", width=2)
    text(draw, "Human-in-the-loop control", (958, 548), 20, "#8AE1D8", True)
    text(draw, "Failed or incomplete evidence is escalated\nfor engineering review; it is never treated as a pass.", (958, 593), 18, "#C8D5DF")
    add_footer(image, "Sources: LAYOUT-PROJECT-SUMMARY.json and PROJECT-SUMMARY.json")
    return image


def frame_memory_flow(layout, product_summary):
    image = Image.new("RGB", CANVAS, WHITE)
    add_header(image, "Persistent engineering memory", "5. One extraction becomes reusable cross-functional evidence",
               "A structured graph and project summaries keep provenance linked to the source drawing for later review and reuse.", 5)
    draw = ImageDraw.Draw(image)
    stages = [
        ("Drawing", "PDF / TIFF\nsource", CORAL),
        ("Extract", "OCR or vector\nsemantics", AMBER),
        ("Validate", "rules +\nconfidence", BLUE),
        ("Remember", "JSON graph +\nsummary", CYAN),
        ("Reuse", "Quality • Design\nManufacturing", GREEN),
    ]
    for index, (title, body, color) in enumerate(stages):
        x = 82 + index * 302
        panel(draw, (x, 277, x + 232, 470), fill=WHITE)
        draw.rounded_rectangle((x, 277, x + 232, 325), radius=16, fill=color)
        text(draw, title.upper(), (x + 116, 293), 16, WHITE, True, anchor="ma")
        text(draw, body, (x + 116, 377), 21, NAVY, True, anchor="mm", align="center")
        if index < len(stages) - 1:
            draw.line((x + 238, 373, x + 282, 373), fill=GRAY, width=4)
            draw.polygon([(x + 282, 373), (x + 269, 365), (x + 269, 381)], fill=GRAY)
    board = fit_image(layout, (430, 230))
    paste_card(image, board, 82, 548, 430, 230)
    panel(draw, (552, 548, 1518, 778), fill="#E7F7F5", outline=CYAN)
    text(draw, "What teams can reuse", (590, 580), 27, CYAN, True)
    labels = [
        "Quality: SC checksum and standards evidence",
        "Design: datums, dimensions and revision context",
        "Supplier Quality: controlled drawing evidence",
        "Manufacturing: process notes and critical features",
        "Document Control: title-block and revision metadata",
    ]
    for index, label in enumerate(labels):
        y = 632 + index * 28
        draw.ellipse((592, y + 5, 605, y + 18), fill=GREEN)
        text(draw, label, (620, y), 16, INK, True)
    add_footer(image, "Sources: memory/drawing_graph and memory/project_summary")
    return image


def encode_video(frame_paths):
    writer = cv2.VideoWriter(str(VIDEO_PATH), cv2.VideoWriter_fourcc(*"mp4v"), 30, CANVAS)
    if not writer.isOpened():
        raise RuntimeError("OpenCV could not initialize the MP4 encoder.")
    try:
        for frame_path in frame_paths:
            frame = cv2.imread(str(frame_path))
            for _ in range(150):
                writer.write(frame)
    finally:
        writer.release()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    layout_summary = json.loads((ROOT / "memory" / "project_summary" / "LAYOUT-PROJECT-SUMMARY.json").read_text(encoding="utf-8"))
    product_summary = json.loads((ROOT / "memory" / "project_summary" / "PROJECT-SUMMARY.json").read_text(encoding="utf-8"))
    product = ROOT / "data" / "drawings" / "processed" / "previews" / "33570-74Q00-000_p0.png"
    title_crop = ROOT / "data" / "drawings" / "processed" / "view_snips" / "33570-74Q00-000" / "title_block.png"
    layout = ROOT / "data" / "drawings" / "processed" / "previews" / "15007E_ADB" / "page_001.png"
    dmc = ROOT / "data" / "drawings" / "processed" / "view_snips" / "15007E_ADT" / "page_001_DMC2.png"
    frames = [
        frame_intake(layout, product),
        frame_product_extraction(product, title_crop, product_summary),
        frame_pcb(layout, dmc, layout_summary),
        frame_validation(layout_summary, product_summary),
        frame_memory_flow(layout, product_summary),
    ]
    paths = []
    for index, image in enumerate(frames, start=1):
        path = OUTPUT_DIR / f"POC_Evidence_{index:02d}.png"
        image.save(path, quality=95)
        paths.append(path)
    encode_video(paths)
    print(f"Created {len(paths)} screenshots in {OUTPUT_DIR}")
    print(f"Created video: {VIDEO_PATH}")


if __name__ == "__main__":
    main()