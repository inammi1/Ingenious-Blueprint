"""
Proof-of-concept extraction pipeline for automotive drawing intelligence.
Runs OCR against known Hella drawing-template regions (title block, revision/
compliance table, parts list) plus a full-page keyword scan for standards
citations and special-characteristic flags (SC/F, SC/L, SC/S, IC/P).

Outputs, per drawing:
- view snip crops (title block / revision-compliance / parts list)
- raw OCR text per region (traceability)
- structured JSON memory record following .planning/research/DRAWING-SCHEMA.json
"""
import json
import os
import re
from pathlib import Path

import pytesseract
from PIL import Image

from enhance_poc_extract import validate_sc_checksum

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
Image.MAX_IMAGE_PIXELS = 400_000_000

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "drawings" / "raw"
SNIP_DIR = PROJECT_ROOT / "data" / "drawings" / "processed" / "view_snips"
OCR_TEXT_DIR = PROJECT_ROOT / "data" / "drawings" / "processed" / "ocr_text"
MEMORY_DIR = PROJECT_ROOT / "memory" / "drawing_graph"

# Regions as fractions of (width, height): (x0, y0, x1, y1). Derived from
# visual inspection of the Hella corporate drawing template (consistent
# across the 4 sample drawings).
REGIONS = {
    "title_block": (0.60, 0.78, 1.0, 1.0),
    "revision_compliance": (0.55, 0.55, 1.0, 0.78),
    "parts_list": (0.0, 0.78, 0.60, 1.0),
}

STANDARDS_PATTERN = re.compile(
    r"\b(ISO[\s-]?\d{3,5}(?:-\d+)?|HN\s?\d{4,6}(?:-\d{2})?|VDG-?P\d{3}|VDA\s?\d{1,3}"
    r"|REACH|ELV\s?2005/EC|IMDS|ISIR|UN\s?ECE\s?R\d+|AIS-\d+)",
    re.IGNORECASE,
)
SC_PATTERN = re.compile(r"\b(SC[/\\]?[SLF]|IC[/\\]?P)\b", re.IGNORECASE)


def ocr_region(im, frac_box, lang="eng"):
    w, h = im.size
    x0, y0, x1, y1 = frac_box
    box = (int(w * x0), int(h * y0), int(w * x1), int(h * y1))
    crop = im.crop(box)
    text = pytesseract.image_to_string(crop, lang=lang, config="--psm 6")
    return crop, text, box


def context_snippets(text, pattern, window=40):
    hits = []
    for m in pattern.finditer(text):
        start = max(0, m.start() - window)
        end = min(len(text), m.end() + window)
        snippet = text[start:end].replace("\n", " ").strip()
        hits.append({"match": m.group(0), "context": snippet})
    return hits


def parse_title_block(text):
    def find(pattern, default=None):
        m = re.search(pattern, text, re.IGNORECASE)
        return m.group(1).strip() if m else default

    # "System-ID" label varies across templates (e.g. "System-ID:" vs "DC System"),
    # but is always followed by a long comma/dot-separated digit run.
    system_id = find(r"System[\w\s-]{0,15}?(\d[\d,.\s]{7,40}\d)")
    title = (
        find(r"([A-Z][A-Z0-9 ,()/\-]{4,70}\[[^\]]{1,40}\])")
        or find(r"([A-Z][A-Z0-9 ,./]{3,40}(?:ASSY|SENSOR|HEATSINK|CONVERTER)[A-Z0-9 ,./]{0,40})")
    )
    return {
        "title": title,
        "ordering_no_material_no": find(r"([A-Z0-9]{2,4}\s?\d{3}[.,]\d{3}[-.,]\d{1,3})"),
        # document number is embedded in the System-ID string (first comma/dot-separated block)
        "document_no": (re.split(r"[,.\s]", system_id)[0].strip() if system_id else None),
        "revision": find(r"\bRevision\b\s*\n?\D{0,20}([A-Z]{1,2}\b)"),
        "version": find(r"\bVersion\b\s*\n?(\d{1,3})"),
        "scale": find(r"(\b1\s?:\s?\d\b)"),
        "date_released": find(r"(\d{4}-\d{2}-\d{2})"),
        "weight": find(r"([\d.,]+)\s?G\b"),
        "department": find(r"\b([A-Z]{2,4}-[A-Z]\s?\([A-Z]{2}\))"),
        "status": find(r"Status:?\s*\n?([^\n]{3,40})"),
        "pep_phase": find(r"PEP-Phase:?\s*\n?([^\n]{3,30})"),
        "system_id": system_id,
        "page_of": find(r"Page:?\s*\n?(\d{1,4})"),
        "format": find(r"Format\}?\s*[:.]?\s*([A-Z]\d)"),
        "document_content": find(r"content:?\s*\n?([^\n]{3,60})"),
    }


def process_drawing(fname):
    path = os.path.join(RAW_DIR, fname)
    drawing_id = os.path.splitext(fname)[0]
    im = Image.open(path).convert("RGB")

    snip_out = os.path.join(SNIP_DIR, drawing_id)
    text_out = os.path.join(OCR_TEXT_DIR, drawing_id)
    os.makedirs(snip_out, exist_ok=True)
    os.makedirs(text_out, exist_ok=True)

    region_text = {}
    region_boxes = {}
    for region_name, frac_box in REGIONS.items():
        crop, text, box = ocr_region(im, frac_box)
        crop.save(os.path.join(snip_out, f"{region_name}.png"))
        with open(os.path.join(text_out, f"{region_name}.txt"), "w", encoding="utf-8") as f:
            f.write(text)
        region_text[region_name] = text
        region_boxes[region_name] = box

    # Full-page downscaled OCR pass for standards + special-characteristic keyword scan
    w, h = im.size
    max_dim = 4800
    scale = min(1.0, max_dim / max(w, h))
    scan_im = im.resize((int(w * scale), int(h * scale))) if scale < 1.0 else im
    full_text = pytesseract.image_to_string(scan_im, lang="eng", config="--psm 11")
    with open(os.path.join(text_out, "full_page_scan.txt"), "w", encoding="utf-8") as f:
        f.write(full_text)

    standards_hits = context_snippets(full_text, STANDARDS_PATTERN)
    sc_hits = context_snippets(full_text, SC_PATTERN)

    # Dedup standards codes (normalize whitespace/case) while keeping first context
    seen = {}
    for hit in standards_hits:
        key = re.sub(r"\s+", "", hit["match"]).upper()
        seen.setdefault(key, hit)
    standards_unique = list(seen.values())

    sc_counts = {"SC_S": 0, "SC_L": 0, "SC_F": 0, "IC_P": 0}
    for hit in sc_hits:
        key = re.sub(r"[/\\]", "_", hit["match"]).upper()
        if key in sc_counts:
            sc_counts[key] += 1

    sc_checksum = validate_sc_checksum(full_text, sc_counts)

    record = {
        "drawing_id": drawing_id,
        "source_file": path,
        "image_size": {"width": w, "height": h},
        "title_block": parse_title_block(region_text["title_block"]),
        "revision_compliance_raw_text": region_text["revision_compliance"],
        "parts_list_raw_text": region_text["parts_list"],
        "standards_and_certifications_detected": standards_unique,
        "special_characteristics": {
            "occurrence_counts_from_full_page_scan": sc_counts,
            "raw_mentions": sc_hits[:50],
            "checksum_validation": sc_checksum.to_dict(),
        },
        "region_boxes_pixels": region_boxes,
        "view_snips": {k: os.path.join(snip_out, f"{k}.png") for k in REGIONS},
        "ocr_confidence_note": (
            "POC regex-based parsing on Tesseract OCR output; fields should be "
            "human-verified before use in engineering decisions."
        ),
    }

    os.makedirs(MEMORY_DIR, exist_ok=True)
    with open(os.path.join(MEMORY_DIR, f"{drawing_id}.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)

    print(f"[OK] {drawing_id}")
    print(f"     title_block.title = {record['title_block']['title']!r}")
    print(f"     document_no       = {record['title_block']['document_no']!r}")
    print(f"     standards found    = {[h['match'] for h in standards_unique]}")
    print(f"     SC counts (scan)   = {sc_counts}")
    print(f"     SC checksum        = {sc_checksum.status}: {sc_checksum.evidence}")
    return record


def main():
    records = []
    for fname in os.listdir(RAW_DIR):
        if fname.lower().endswith((".tif", ".tiff")):
            records.append(process_drawing(fname))

    checksum_status_counts = {}
    for record in records:
        status = record["special_characteristics"]["checksum_validation"]["status"]
        checksum_status_counts[status] = checksum_status_counts.get(status, 0) + 1

    summary = {
        "project": "Automotive Drawing Intelligence Hub - POC",
        "drawing_count": len(records),
        "sc_checksum_status_counts": checksum_status_counts,
        "drawings": [
            {
                "drawing_id": r["drawing_id"],
                "title": r["title_block"]["title"],
                "document_no": r["title_block"]["document_no"],
                "standards_detected": [h["match"] for h in r["standards_and_certifications_detected"]],
                "sc_counts": r["special_characteristics"]["occurrence_counts_from_full_page_scan"],
                "sc_checksum": r["special_characteristics"]["checksum_validation"],
            }
            for r in records
        ],
    }
    proj_dir = PROJECT_ROOT / "memory" / "project_summary"
    os.makedirs(proj_dir, exist_ok=True)
    with open(os.path.join(proj_dir, "PROJECT-SUMMARY.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print("\nProject summary written to memory/project_summary/PROJECT-SUMMARY.json")


if __name__ == "__main__":
    main()
