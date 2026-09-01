"""Create a video that presents a fresh, real POC execution log and its outputs."""

from pathlib import Path
import re

import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
MEDIA_DIR = ROOT / "exports" / "poc_execution"
LOG_PATH = MEDIA_DIR / "POC_Execution_Log.txt"
VIDEO_PATH = MEDIA_DIR / "Ingenious_Blueprint_Actual_Execution_Trace.mp4"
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
TERMINAL = "#0E1C27"
TERM_TEXT = "#D3E2EE"


def font(size, bold=False, mono=False):
    paths = []
    if mono:
        paths.extend(["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/cour.ttf"])
    if bold:
        paths.extend(["C:/Windows/Fonts/aptosbd.ttf", "C:/Windows/Fonts/arialbd.ttf"])
    paths.extend(["C:/Windows/Fonts/aptos.ttf", "C:/Windows/Fonts/arial.ttf"])
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text(draw, value, xy, size=26, fill=INK, bold=False, anchor=None, align="left", mono=False):
    draw.multiline_text(xy, value, font=font(size, bold, mono), fill=fill, anchor=anchor,
                        align=align, spacing=max(4, size // 5))


def panel(draw, box, fill=WHITE, outline=LIGHT, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def fit_image(path, size):
    return ImageOps.fit(Image.open(path).convert("RGB"), size, method=Image.Resampling.LANCZOS)


def header(image, step, title, subtitle):
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((62, 35, 325, 77), radius=17, fill="#E7F7F5")
    text(draw, f"RECORDED EXECUTION | STEP {step}", (83, 47), 15, CYAN, True)
    text(draw, title, (62, 105), 40, NAVY, True)
    text(draw, subtitle, (64, 165), 20, GRAY)
    text(draw, f"0{step}", (1535, 55), 17, GRAY, True, anchor="rm")


def footer(image, source):
    draw = ImageDraw.Draw(image)
    draw.line((62, 850, 1538, 850), fill=LIGHT, width=2)
    text(draw, "INTERNAL | Fresh execution captured in POC_Execution_Log.txt", (64, 865), 13, GRAY)
    text(draw, source, (1535, 865), 13, GRAY, anchor="ra")


def terminal(draw, lines, box, title="Windows PowerShell", highlight=None):
    x0, y0, x1, y1 = box
    panel(draw, box, fill=TERMINAL, outline=TERMINAL, radius=16)
    draw.rounded_rectangle((x0, y0, x1, y0 + 42), radius=16, fill="#1B3141")
    draw.rectangle((x0, y0 + 23, x1, y0 + 42), fill="#1B3141")
    for offset, color in zip((25, 48, 71), ("#F05D5E", "#F2B134", "#2E8B57")):
        draw.ellipse((x0 + offset, y0 + 14, x0 + offset + 12, y0 + 26), fill=color)
    text(draw, title, (x0 + 98, y0 + 12), 15, "#B8C8D5", True)
    max_lines = int((y1 - y0 - 64) / 25)
    display = lines[-max_lines:]
    y = y0 + 57
    for line in display:
        color = TERM_TEXT
        if line.startswith("==="):
            color = "#8AE1D8"
        elif "[OK]" in line or "passed" in line or "TestExitCode=0" in line:
            color = "#8BE0A5"
        elif "checksum" in line and "fail" in line:
            color = "#FFC878"
        elif highlight and highlight.lower() in line.lower():
            color = "#8AE1D8"
        line = line[:112]
        text(draw, line, (x0 + 22, y), 15, color, mono=True)
        y += 25


def log_section(log_text, start, end=None):
    fragment = log_text.split(start, 1)[1] if start in log_text else ""
    if end and end in fragment:
        fragment = fragment.split(end, 1)[0]
    return [line.rstrip() for line in fragment.splitlines() if line.strip()]


def source_frame(product, pcb):
    image = Image.new("RGB", CANVAS, WHITE)
    header(image, 1, "Source drawings enter the workspace", "The execution starts with real automotive product drawings and PCB layout PDFs.")
    draw = ImageDraw.Draw(image)
    left = fit_image(product, (680, 500))
    right = fit_image(pcb, (680, 500))
    image.paste(left, (62, 242))
    image.paste(right, (858, 242))
    draw.rounded_rectangle((83, 690, 371, 729), radius=13, fill=NAVY)
    text(draw, "PRODUCT TIFF INPUT", (105, 702), 14, WHITE, True)
    draw.rounded_rectangle((879, 690, 1154, 729), radius=13, fill=NAVY)
    text(draw, "PCB PDF INPUT", (901, 702), 14, WHITE, True)
    text(draw, "Actual commands shown next: product OCR extraction → vector extraction → automated tests → output reuse", (800, 783), 18, NAVY, True, anchor="ma")
    footer(image, "Input folders: data/drawings/raw and data/training data")
    return image


def product_frame(lines, product, crop):
    image = Image.new("RGB", CANVAS, MIST)
    header(image, 2, "Actual run: product drawing OCR extraction", "Command output shown here was captured from a fresh execution of scripts/poc_extract.py.")
    draw = ImageDraw.Draw(image)
    terminal(draw, ["PS> python scripts/poc_extract.py", *lines], (62, 235, 968, 760), highlight="SC checksum")
    visual = fit_image(product, (490, 315))
    image.paste(visual, (1040, 235))
    draw.rounded_rectangle((1040, 235, 1530, 550), radius=15, outline=LIGHT, width=2)
    title = fit_image(crop, (490, 146))
    image.paste(title, (1040, 590))
    draw.rounded_rectangle((1040, 590, 1530, 736), radius=15, outline=CORAL, width=2)
    text(draw, "Source crop retained for review", (1285, 756), 14, CORAL, True, anchor="ma")
    footer(image, "Actual output: memory/project_summary/PROJECT-SUMMARY.json")
    return image


def pcb_frame(lines, pcb, dmc):
    image = Image.new("RGB", CANVAS, WHITE)
    header(image, 3, "Actual run: PCB vector extraction", "Command output shown here was captured from a fresh execution of scripts/extract_layout_drawings.py.")
    draw = ImageDraw.Draw(image)
    terminal(draw, ["PS> python scripts/extract_layout_drawings.py --input-dir data/training data --glob 15007E_*.pdf --dpi 150", *lines],
             (62, 235, 910, 690))
    board = fit_image(pcb, (550, 390))
    image.paste(board, (980, 235))
    draw.rounded_rectangle((980, 235, 1530, 625), radius=15, outline=LIGHT, width=2)
    marker = fit_image(dmc, (150, 150))
    image.paste(marker, (1300, 532))
    draw.rounded_rectangle((1300, 532, 1450, 682), radius=12, outline=CYAN, width=2)
    panel(draw, (62, 722, 910, 785), fill=NAVY, outline=NAVY)
    text(draw, "Generated: 3 graph records • 15 pages • coordinate-level reference inventory • project summary", (92, 743), 17, WHITE, True)
    footer(image, "Actual output: memory/drawing_graph/15007E_*.json")
    return image


def test_frame(lines, layout_summary):
    image = Image.new("RGB", CANVAS, MIST)
    header(image, 4, "Actual run: automated checks verify the pipeline", "The test output and validation counts below come from the fresh execution log and generated summaries.")
    draw = ImageDraw.Draw(image)
    terminal(draw, ["PS> python -m pytest tests -q", *lines], (62, 235, 830, 735), highlight="8 passed")
    panel(draw, (890, 235, 1535, 735), fill=NAVY, outline=NAVY)
    text(draw, "PCB validation results", (934, 276), 29, WHITE, True)
    passed = layout_summary["validation_summary"]["pass"]
    not_evaluable = layout_summary["validation_summary"]["not_evaluable"]
    text(draw, str(passed), (1035, 385), 70, "#8BE0A5", True, anchor="mm")
    text(draw, "rules passed", (1035, 448), 18, WHITE, True, anchor="mm")
    text(draw, str(not_evaluable), (1350, 385), 70, AMBER, True, anchor="mm")
    text(draw, "not evaluable", (1350, 448), 18, WHITE, True, anchor="mm")
    draw.line((1192, 340, 1192, 490), fill="#2B4C63", width=2)
    text(draw, "8 focused tests passed", (1213, 559), 25, "#8AE1D8", True, anchor="ma")
    text(draw, "The POC reports insufficient evidence honestly\nrather than declaring unverified compliance.", (1213, 608), 19, "#C8D5DF", anchor="ma", align="center")
    footer(image, "Actual output: pytest tests -q and LAYOUT-PROJECT-SUMMARY.json")
    return image


def output_frame(lines, pcb, product_summary):
    image = Image.new("RGB", CANVAS, WHITE)
    header(image, 5, "Outputs become reusable evidence for multiple teams", "The same execution creates traceable artifacts that Quality, Design, Manufacturing and Document Control can reuse.")
    draw = ImageDraw.Draw(image)
    terminal(draw, lines, (62, 235, 785, 735), title="Generated artifact inventory")
    board = fit_image(pcb, (310, 220))
    image.paste(board, (850, 245))
    draw.rounded_rectangle((850, 245, 1160, 465), radius=14, outline=LIGHT, width=2)
    panel(draw, (1210, 245, 1535, 465), fill="#E7F7F5", outline=CYAN)
    text(draw, "Reusable outputs", (1238, 275), 23, CYAN, True)
    text(draw, "• Drawing graphs\n• Project summaries\n• OCR/vector evidence\n• Validation results", (1238, 327), 18, INK, True)
    use_cases = ["Quality: critical characteristics", "Design: drawing interpretation", "Manufacturing: process notes", "Document Control: revisions"]
    for index, item in enumerate(use_cases):
        y = 545 + index * 44
        draw.ellipse((875, y + 5, 890, y + 20), fill=GREEN)
        text(draw, item, (913, y), 20, NAVY, True)
    checksum = product_summary["sc_checksum_status_counts"]
    text(draw, f"Product checksum: {checksum['fail']} review gaps exposed; {checksum['not_evaluable']} not evaluable", (850, 753), 16, CORAL, True)
    footer(image, "Generated folders: memory/drawing_graph and memory/project_summary")
    return image


def encode(frame_paths):
    writer = cv2.VideoWriter(str(VIDEO_PATH), cv2.VideoWriter_fourcc(*"mp4v"), 30, CANVAS)
    if not writer.isOpened():
        raise RuntimeError("OpenCV could not initialize the MP4 encoder.")
    try:
        for path in frame_paths:
            frame = cv2.imread(str(path))
            for _ in range(180):
                writer.write(frame)
    finally:
        writer.release()


def main():
    if not LOG_PATH.exists():
        raise FileNotFoundError(f"Run the POC commands first; missing {LOG_PATH}")
    log_text = LOG_PATH.read_text(encoding="utf-8")
    layout_summary = __import__("json").loads((ROOT / "memory" / "project_summary" / "LAYOUT-PROJECT-SUMMARY.json").read_text(encoding="utf-8"))
    product_summary = __import__("json").loads((ROOT / "memory" / "project_summary" / "PROJECT-SUMMARY.json").read_text(encoding="utf-8"))
    product_lines = log_section(log_text, "=== 01 Product drawing OCR extraction", "=== 02 PCB vector extraction")
    pcb_lines = log_section(log_text, "=== 02 PCB vector extraction", "=== 03 Automated validation")
    test_lines = log_section(log_text, "=== 03 Automated validation", "=== 04 Generated outputs")
    output_lines = log_section(log_text, "=== 04 Generated outputs")
    product = ROOT / "data" / "drawings" / "processed" / "previews" / "33570-74Q00-000_p0.png"
    crop = ROOT / "data" / "drawings" / "processed" / "view_snips" / "33570-74Q00-000" / "title_block.png"
    pcb = ROOT / "data" / "drawings" / "processed" / "previews" / "15007E_ADB" / "page_001.png"
    dmc = ROOT / "data" / "drawings" / "processed" / "view_snips" / "15007E_ADT" / "page_001_DMC2.png"
    frames = [
        source_frame(product, pcb),
        product_frame(product_lines, product, crop),
        pcb_frame(pcb_lines, pcb, dmc),
        test_frame(test_lines, layout_summary),
        output_frame(output_lines, pcb, product_summary),
    ]
    paths = []
    for index, frame in enumerate(frames, start=1):
        path = MEDIA_DIR / f"Actual_Execution_{index:02d}.png"
        frame.save(path)
        paths.append(path)
    encode(paths)
    print(f"Created {len(paths)} execution frames")
    print(f"Created {VIDEO_PATH}")


if __name__ == "__main__":
    main()