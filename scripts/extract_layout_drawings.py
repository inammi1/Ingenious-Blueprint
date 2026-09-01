"""Extract dense PCB layout drawings from native-vector PDF exports.

The layout pipeline prefers embedded PDF text and coordinates over OCR. It
renders high-resolution evidence images, preserves per-page text, classifies
plot layers, and inventories component references with point-space bounding
boxes. OCR is intentionally not used when the PDF already contains exact
vector text.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
from typing import Iterable, Sequence

import pymupdf


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT_DIR = PROJECT_ROOT / "data" / "training data"
RAW_DIR = PROJECT_ROOT / "data" / "drawings" / "raw"
PREVIEW_DIR = PROJECT_ROOT / "data" / "drawings" / "processed" / "previews"
SNIP_DIR = PROJECT_ROOT / "data" / "drawings" / "processed" / "view_snips"
TEXT_DIR = PROJECT_ROOT / "data" / "drawings" / "processed" / "ocr_text"
MEMORY_DIR = PROJECT_ROOT / "memory" / "drawing_graph"
SUMMARY_PATH = PROJECT_ROOT / "memory" / "project_summary" / "LAYOUT-PROJECT-SUMMARY.json"

REFERENCE_PATTERN = re.compile(
    r"(?:DMC|TP|CK|IC|RN|AD|MV|ST|R|C|L|D|Q|T|F)\d+",
    re.IGNORECASE,
)
STANDARD_PATTERN = re.compile(
    r"\b(?:IPC(?:/[A-Z]+)?[- ]?[A-Z]?\d{3,4}[A-Z]?(?:[-/]\d+)?"
    r"|IEC\s?\d{4,6}(?:-\d+)*|ISO\s?\d{3,6}(?:-\d+)*"
    r"|ASME\s?Y14\.5|UL\s?\d{2,4}|J-STD-\d{3}"
    r"|JEDEC\s?JESD\d+|VDA\s?\d+(?:\.\d+)?)\b",
    re.IGNORECASE,
)
PLOT_LABEL_PATTERN = re.compile(r"\[\s*([^\]]+)\s*\]\s*-\s*PCB", re.IGNORECASE)
FORMAT_VERSION_PATTERN = re.compile(r"\b(A\dL)\s*/\s*(\d+\.\d+)\b", re.IGNORECASE)
GENERATED_PATTERN = re.compile(
    r"\b([A-Za-z][\w.-]*)\s*/\s*(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})\b"
)
DEVICE_PATTERN = re.compile(r"Device\s+No:\s*\[([^\]]+)\]", re.IGNORECASE)
CAD_LAYER_ID_PATTERN = re.compile(r"\b\d+C[A-Z0-9_-]{4,}\b", re.IGNORECASE)

REFERENCE_CATEGORIES = {
    "TP": ("test_point", "high"),
    "IC": ("integrated_circuit", "high"),
    "RN": ("resistor_network", "high"),
    "DMC": ("data_matrix_marking", "high"),
    "R": ("resistor", "high"),
    "C": ("capacitor", "high"),
    "L": ("inductor", "high"),
    "D": ("diode", "high"),
    "Q": ("transistor", "medium"),
    "F": ("fuse", "medium"),
    "T": ("transistor_or_transformer", "low"),
    "CK": ("connector_or_contact", "low"),
    "ST": ("connector_or_terminal", "low"),
    "MV": ("manufacturer_specific_device", "low"),
    "AD": ("manufacturer_specific_device", "low"),
}


def relative_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path.resolve())


def normalized_bbox(values: Sequence[float]) -> dict[str, float]:
    x0, y0, x1, y1 = values[:4]
    return {
        "x0": round(float(x0), 3),
        "y0": round(float(y0), 3),
        "x1": round(float(x1), 3),
        "y1": round(float(y1), 3),
    }


def reference_prefix(reference: str) -> str:
    match = re.match(r"[A-Z]+", reference)
    return match.group(0) if match else "UNKNOWN"


def natural_reference_key(reference: str) -> tuple[str, int, str]:
    match = re.fullmatch(r"([A-Z]+)(\d+)", reference)
    if not match:
        return reference, -1, reference
    return match.group(1), int(match.group(2)), reference


def token_references(token: str) -> list[str]:
    """Return references only when they cover the complete alphanumeric token."""
    compact = re.sub(r"[^A-Za-z0-9]", "", token)
    matches = [match.group(0).upper() for match in REFERENCE_PATTERN.finditer(compact)]
    if not matches or "".join(matches) != compact.upper():
        return []
    return matches


def extract_reference_designators(words: Iterable[Sequence[object]]) -> list[dict[str, object]]:
    occurrences: dict[str, list[dict[str, object]]] = defaultdict(list)
    seen_locations: set[tuple[str, float, float, float, float]] = set()

    for word in words:
        if len(word) < 5:
            continue
        source_token = str(word[4])
        for reference in token_references(source_token):
            location_key = (
                reference,
                round(float(word[0]), 3),
                round(float(word[1]), 3),
                round(float(word[2]), 3),
                round(float(word[3]), 3),
            )
            if location_key in seen_locations:
                continue
            seen_locations.add(location_key)
            occurrences[reference].append(
                {
                    "bbox_points": normalized_bbox(word),
                    "source_token": source_token,
                }
            )

    references = []
    for reference in sorted(occurrences, key=natural_reference_key):
        prefix = reference_prefix(reference)
        category, confidence = REFERENCE_CATEGORIES.get(prefix, ("unknown", "low"))
        references.append(
            {
                "reference": reference,
                "prefix": prefix,
                "category": category,
                "category_confidence": confidence,
                "occurrence_count": len(occurrences[reference]),
                "locations": occurrences[reference],
            }
        )
    return references


def classify_page(text: str, source_stem: str, references: Sequence[dict[str, object]]) -> dict[str, object]:
    label_match = PLOT_LABEL_PATTERN.search(text)
    raw_label = label_match.group(1).strip() if label_match else None
    normalized_label = raw_label.upper() if raw_label else None
    mirrored = "mirrored" in text.lower()

    if normalized_label == "BPMOTTOB":
        normalized_label = "BPBOTTOM"
        mirrored = True

    reference_names = {str(item["reference"]) for item in references}
    if source_stem.upper().endswith("_ADT"):
        plot_kind, side, layer = "assembly_drawing", "top", "TOP"
        evidence = "inferred from ADT filename suffix"
    elif source_stem.upper().endswith("_ADB"):
        plot_kind, side, layer = "assembly_drawing", "bottom", "BOTTOM"
        evidence = "inferred from ADB filename suffix"
    elif "assembly plot" in text.lower():
        plot_kind, layer = "assembly_plot", "ASSEMBLY"
        side = "top" if "DMC2" in reference_names and "DMC1" not in reference_names else "bottom"
        evidence = "footer label plus DMC1/DMC2 side marker"
    elif normalized_label and normalized_label.startswith("BP"):
        plot_kind = "component_placement_plot"
        side = "top" if normalized_label == "BPTOP" else "bottom"
        layer = normalized_label
        evidence = "explicit PCB footer layer label"
    elif normalized_label in {"2C", "3C", "4C", "5C"}:
        plot_kind, side, layer = "copper_layer_plot", "internal", normalized_label
        evidence = "explicit PCB footer layer label"
    elif normalized_label in {"TOP", "BOTTOM"}:
        plot_kind = "copper_layer_plot"
        side = normalized_label.lower()
        layer = normalized_label
        evidence = "explicit PCB footer layer label"
    else:
        plot_kind, side, layer = "unclassified_layout_plot", "unknown", normalized_label
        evidence = "no recognized page or filename label"

    return {
        "plot_kind": plot_kind,
        "side": side,
        "layer": layer,
        "raw_layer_label": raw_label,
        "mirrored": mirrored,
        "classification_evidence": evidence,
    }


def parse_page_metadata(
    text: str,
    source_stem: str,
    references: Sequence[dict[str, object]],
) -> dict[str, object]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    format_match = FORMAT_VERSION_PATTERN.search(text)
    generated_match = GENERATED_PATTERN.search(text)
    device_match = DEVICE_PATTERN.search(text)
    cad_layer_ids = sorted(set(CAD_LAYER_ID_PATTERN.findall(text)))
    classification = classify_page(text, source_stem, references)

    return {
        **classification,
        "plot_format": format_match.group(1) if format_match else None,
        "plot_version": format_match.group(2) if format_match else None,
        "generated_by": generated_match.group(1) if generated_match else None,
        "generated_at": (
            f"{generated_match.group(2)}T{generated_match.group(3)}" if generated_match else None
        ),
        "device_no": device_match.group(1) if device_match else None,
        "cad_layer_ids": cad_layer_ids,
        "page_edge_labels": [
            line
            for line in lines
            if "PCB:" in line or "Assembly plot" in line or FORMAT_VERSION_PATTERN.search(line)
        ],
    }


def reference_summary(references: Sequence[dict[str, object]]) -> dict[str, object]:
    by_prefix = Counter(str(reference["prefix"]) for reference in references)
    by_category = Counter(str(reference["category"]) for reference in references)
    return {
        "unique_reference_count": len(references),
        "unique_counts_by_prefix": dict(sorted(by_prefix.items())),
        "unique_counts_by_category": dict(sorted(by_category.items())),
    }


def render_clip(page: pymupdf.Page, output_path: Path, dpi: int, clip: pymupdf.Rect | None = None) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pixmap = page.get_pixmap(dpi=dpi, alpha=False, annots=True, clip=clip)
    pixmap.save(output_path)


def write_page_artifacts(
    page: pymupdf.Page,
    drawing_id: str,
    page_number: int,
    text: str,
    references: Sequence[dict[str, object]],
    dpi: int,
) -> dict[str, object]:
    page_name = f"page_{page_number:03d}"
    text_path = TEXT_DIR / drawing_id / f"{page_name}_embedded.txt"
    preview_path = PREVIEW_DIR / drawing_id / f"{page_name}.png"
    header_path = SNIP_DIR / drawing_id / f"{page_name}_header.png"
    footer_path = SNIP_DIR / drawing_id / f"{page_name}_footer.png"

    text_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.write_text(text, encoding="utf-8")
    render_clip(page, preview_path, dpi)

    header_clip = pymupdf.Rect(0, 0, page.rect.width, min(42, page.rect.height))
    footer_clip = pymupdf.Rect(0, max(0, page.rect.height - 50), page.rect.width, page.rect.height)
    render_clip(page, header_path, dpi, header_clip)
    render_clip(page, footer_path, dpi, footer_clip)

    marking_snips = []
    for reference in references:
        if reference["prefix"] != "DMC":
            continue
        location = reference["locations"][0]["bbox_points"]
        clip = pymupdf.Rect(location["x0"], location["y0"], location["x1"], location["y1"])
        clip = (clip + (-30, -30, 30, 30)) & page.rect
        snip_path = SNIP_DIR / drawing_id / f"{page_name}_{reference['reference']}.png"
        render_clip(page, snip_path, max(dpi, 400), clip)
        marking_snips.append(relative_path(snip_path))

    return {
        "embedded_text": relative_path(text_path),
        "preview": relative_path(preview_path),
        "header_snip": relative_path(header_path),
        "footer_snip": relative_path(footer_path),
        "marking_snips": marking_snips,
        "render_dpi": dpi,
    }


def aggregate_reference_inventory(pages: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    inventory: dict[str, dict[str, object]] = {}
    for page in pages:
        for reference in page["reference_designators"]:
            name = str(reference["reference"])
            entry = inventory.setdefault(
                name,
                {
                    "reference": name,
                    "prefix": reference["prefix"],
                    "category": reference["category"],
                    "pages": [],
                    "sides": [],
                },
            )
            entry["pages"].append(page["page_number"])
            if page["metadata"]["side"] not in entry["sides"]:
                entry["sides"].append(page["metadata"]["side"])

    return [inventory[key] for key in sorted(inventory, key=natural_reference_key)]


def process_pdf(source_path: Path, dpi: int) -> dict[str, object]:
    drawing_id = source_path.stem
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / source_path.name
    if source_path.resolve() != raw_path.resolve():
        shutil.copy2(source_path, raw_path)

    document = pymupdf.open(raw_path)
    pages = []
    all_standards: set[str] = set()

    for page_index, page in enumerate(document):
        text = page.get_text("text", sort=True)
        words = page.get_text("words", sort=False)
        references = extract_reference_designators(words)
        metadata = parse_page_metadata(text, drawing_id, references)
        standards = sorted(set(match.group(0) for match in STANDARD_PATTERN.finditer(text)))
        all_standards.update(standards)
        artifacts = write_page_artifacts(
            page,
            drawing_id,
            page_index + 1,
            text,
            references,
            dpi,
        )
        sparse_text = len(text.strip()) < 100
        warnings = []
        if sparse_text:
            warnings.append(
                "Sparse text is expected for copper-only layers; geometry remains available in the vector PDF."
            )
        if not standards:
            warnings.append("No standards citation was explicitly printed on this page.")

        pages.append(
            {
                "page_number": page_index + 1,
                "page_size_points": {
                    "width": round(page.rect.width, 3),
                    "height": round(page.rect.height, 3),
                },
                "metadata": metadata,
                "reference_designators": references,
                "reference_summary": reference_summary(references),
                "explicit_standard_citations": standards,
                "quality_signals": {
                    "extraction_method": "native_pdf_vector_text",
                    "embedded_text_characters": len(text),
                    "word_count": len(words),
                    "vector_primitive_count": len(page.get_drawings()),
                    "embedded_image_count": len(page.get_images(full=True)),
                    "sparse_text": sparse_text,
                },
                "artifacts": artifacts,
                "warnings": warnings,
            }
        )

    record = {
        "drawing_id": drawing_id,
        "drawing_domain": "pcb_layout",
        "source_file": relative_path(raw_path),
        "format": "PDF",
        "page_count": len(pages),
        "document_metadata": {
            str(key).lstrip("/"): str(value) for key, value in (document.metadata or {}).items() if value
        },
        "pages": pages,
        "cross_page_reference_inventory": aggregate_reference_inventory(pages),
        "explicit_standard_citations": sorted(all_standards),
        "applicable_standards_research": ".planning/research/LAYOUT-DRAWING-RESEARCH.md",
        "precision_note": (
            "Text and bounding boxes come from native PDF vector objects in 1/72-inch page points; "
            "300-DPI renders are evidence previews, not the extraction source. Category meanings for "
            "manufacturer-specific prefixes remain low-confidence heuristics."
        ),
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "extractor": "scripts/extract_layout_drawings.py",
    }
    document.close()

    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    output_path = MEMORY_DIR / f"{drawing_id}.json"
    output_path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] {drawing_id}: {len(pages)} page(s) -> {relative_path(output_path)}")
    return record


def page_reference_set(page: dict[str, object]) -> set[str]:
    return {str(reference["reference"]) for reference in page["reference_designators"]}


def compare_reference_sets(
    expected_page: dict[str, object],
    actual_page: dict[str, object],
    comparison: str,
) -> dict[str, object]:
    expected = page_reference_set(expected_page)
    actual = page_reference_set(actual_page)
    missing = sorted(expected - actual, key=natural_reference_key)
    unexpected = sorted(actual - expected, key=natural_reference_key)
    return {
        "comparison": comparison,
        "match": not missing and not unexpected,
        "expected_count": len(expected),
        "actual_count": len(actual),
        "missing_count": len(missing),
        "unexpected_count": len(unexpected),
        "missing_sample": missing[:20],
        "unexpected_sample": unexpected[:20],
    }


def rule_result(
    rule_id: str,
    title: str,
    status: str,
    evidence: str,
    details: object,
) -> dict[str, object]:
    return {
        "rule_id": rule_id,
        "title": title,
        "status": status,
        "evidence": evidence,
        "details": details,
    }


def evaluate_training_set(records: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    by_id = {str(record["drawing_id"]): record for record in records}
    expected_ids = {"15007E_ADT", "15007E_ADB", "15007E_--_LPL"}
    actual_ids = set(by_id)
    results = [
        rule_result(
            "LAY-PKG-001",
            "Expected layout package is complete",
            "pass" if expected_ids == actual_ids else "fail",
            "drawing IDs from this extraction run",
            {
                "expected": sorted(expected_ids),
                "actual": sorted(actual_ids),
                "missing": sorted(expected_ids - actual_ids),
                "unexpected": sorted(actual_ids - expected_ids),
            },
        )
    ]

    if not expected_ids.issubset(actual_ids):
        results.append(
            rule_result(
                "LAY-XDOC-001",
                "Canonical and LPL reference inventories agree",
                "not_evaluable",
                "one or more required package drawings are absent",
                {},
            )
        )
        return results

    top_page = by_id["15007E_ADT"]["pages"][0]
    bottom_page = by_id["15007E_ADB"]["pages"][0]
    lpl_pages = by_id["15007E_--_LPL"]["pages"]

    expected_layers = [
        ("TOP", False),
        ("2C", False),
        ("3C", False),
        ("4C", False),
        ("5C", False),
        ("BOTTOM", False),
        ("BOTTOM", True),
        ("BPTOP", False),
        ("BPBOTTOM", False),
        ("BPBOTTOM", True),
        ("ASSEMBLY", False),
        ("ASSEMBLY", False),
        ("ASSEMBLY", True),
    ]
    actual_layers = [
        (page["metadata"]["layer"], page["metadata"]["mirrored"]) for page in lpl_pages
    ]
    results.append(
        rule_result(
            "LAY-LAYER-001",
            "LPL layer order and mirror states are complete",
            "pass" if actual_layers == expected_layers else "fail",
            "explicit LPL footer labels and mirrored markers",
            {"expected": expected_layers, "actual": actual_layers},
        )
    )

    mirror_comparisons = [
        compare_reference_sets(lpl_pages[5], lpl_pages[6], "BOTTOM vs mirrored BOTTOM"),
        compare_reference_sets(lpl_pages[8], lpl_pages[9], "bpBOTTOM vs mirrored bpBOTTOM"),
        compare_reference_sets(lpl_pages[11], lpl_pages[12], "assembly bottom vs mirrored bottom"),
    ]
    results.append(
        rule_result(
            "LAY-MIRROR-001",
            "Mirrored sheets preserve their source reference inventory",
            "pass" if all(item["match"] for item in mirror_comparisons) else "fail",
            "exact reference-set comparison",
            mirror_comparisons,
        )
    )

    cross_export_comparisons = [
        compare_reference_sets(top_page, lpl_pages[0], "ADT vs TOP copper"),
        compare_reference_sets(top_page, lpl_pages[7], "ADT vs bpTOP"),
        compare_reference_sets(top_page, lpl_pages[10], "ADT vs top assembly plot"),
        compare_reference_sets(bottom_page, lpl_pages[5], "ADB vs BOTTOM copper"),
        compare_reference_sets(bottom_page, lpl_pages[8], "ADB vs bpBOTTOM"),
        compare_reference_sets(bottom_page, lpl_pages[11], "ADB vs bottom assembly plot"),
    ]
    results.append(
        rule_result(
            "LAY-XDOC-001",
            "Canonical and LPL reference inventories agree",
            "pass" if all(item["match"] for item in cross_export_comparisons) else "fail",
            "exact reference-set comparison across ADT, ADB, copper, placement, and assembly plots",
            cross_export_comparisons,
        )
    )

    marker_checks = []
    for page_name, page, expected_marker in [
        ("ADT", top_page, "DMC2"),
        ("ADB", bottom_page, "DMC1"),
        ("LPL TOP", lpl_pages[0], "DMC2"),
        ("LPL BOTTOM", lpl_pages[5], "DMC1"),
        ("LPL bpTOP", lpl_pages[7], "DMC2"),
        ("LPL bpBOTTOM", lpl_pages[8], "DMC1"),
        ("LPL assembly top", lpl_pages[10], "DMC2"),
        ("LPL assembly bottom", lpl_pages[11], "DMC1"),
    ]:
        present = expected_marker in page_reference_set(page)
        marker_checks.append(
            {"page": page_name, "expected_marker": expected_marker, "present": present}
        )
    results.append(
        rule_result(
            "LAY-MARK-001",
            "Side-specific DMC markers are present",
            "pass" if all(item["present"] for item in marker_checks) else "fail",
            "coordinate-mapped DMC reference tokens",
            marker_checks,
        )
    )

    lpl_users = {page["metadata"]["generated_by"] for page in lpl_pages}
    lpl_timestamps = {page["metadata"]["generated_at"] for page in lpl_pages}
    lpl_formats = {page["metadata"]["plot_format"] for page in lpl_pages}
    metadata_consistent = len(lpl_users) == len(lpl_timestamps) == len(lpl_formats) == 1
    results.append(
        rule_result(
            "LAY-META-001",
            "LPL export metadata is internally consistent",
            "pass" if metadata_consistent else "needs_review",
            "page-edge vector text",
            {
                "generated_by": sorted(str(value) for value in lpl_users),
                "generated_at": sorted(str(value) for value in lpl_timestamps),
                "plot_format": sorted(str(value) for value in lpl_formats),
                "plot_versions": sorted(
                    {str(page["metadata"]["plot_version"]) for page in lpl_pages}
                ),
            },
        )
    )

    all_pages = [page for record in records for page in record["pages"]]
    vector_checks = [
        page["quality_signals"]["extraction_method"] == "native_pdf_vector_text"
        and page["quality_signals"]["vector_primitive_count"] > 0
        for page in all_pages
    ]
    results.append(
        rule_result(
            "LAY-DATA-001",
            "All sheets retain native vector evidence",
            "pass" if all(vector_checks) else "needs_review",
            "PDF text and drawing-object inspection",
            {
                "pages_checked": len(all_pages),
                "native_vector_pages": sum(vector_checks),
                "raster_only_or_empty_pages": len(all_pages) - sum(vector_checks),
            },
        )
    )

    results.append(
        rule_result(
            "LAY-STD-001",
            "Governing standards compliance is established",
            "not_evaluable",
            "no standards are explicitly cited in the supplied plot PDFs",
            {
                "required_inputs": [
                    "controlled fabrication drawing and customer specification",
                    "applicable standard editions and addenda",
                    "native CAM/CAD, stack-up, netlist, BOM, and inspection/test evidence",
                ],
                "research": ".planning/research/LAYOUT-DRAWING-RESEARCH.md",
            },
        )
    )
    return results


def build_summary(records: Sequence[dict[str, object]]) -> dict[str, object]:
    sheet_types = Counter(
        page["metadata"]["plot_kind"] for record in records for page in record["pages"]
    )
    side_counts = Counter(page["metadata"]["side"] for record in records for page in record["pages"])
    physical_side_inventory = {}
    for record in records:
        if record["drawing_id"].upper().endswith(("_ADT", "_ADB")):
            page = record["pages"][0]
            physical_side_inventory[page["metadata"]["side"]] = page["reference_summary"]

    validation_results = evaluate_training_set(records)

    return {
        "project": "Automotive Drawing Intelligence Hub - PCB Layout Training",
        "drawing_count": len(records),
        "page_count": sum(record["page_count"] for record in records),
        "sheet_type_counts": dict(sorted(sheet_types.items())),
        "side_counts": dict(sorted(side_counts.items())),
        "physical_assembly_reference_inventory": physical_side_inventory,
        "validation_summary": dict(
            sorted(Counter(result["status"] for result in validation_results).items())
        ),
        "validation_results": validation_results,
        "drawings": [
            {
                "drawing_id": record["drawing_id"],
                "page_count": record["page_count"],
                "sheet_types": [page["metadata"]["plot_kind"] for page in record["pages"]],
                "sides": [page["metadata"]["side"] for page in record["pages"]],
                "explicit_standard_citations": record["explicit_standard_citations"],
            }
            for record in records
        ],
        "research": ".planning/research/LAYOUT-DRAWING-RESEARCH.md",
        "schema": ".planning/research/LAYOUT-DRAWING-SCHEMA.json",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--glob", default="*.pdf", help="PDF filename glob within --input-dir")
    parser.add_argument("--dpi", type=int, default=300, help="Evidence render resolution")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_files = sorted(args.input_dir.glob(args.glob))
    if not source_files:
        raise SystemExit(f"No PDF files matched {args.glob!r} under {args.input_dir}")
    if args.dpi < 150:
        raise SystemExit("Layout evidence renders must use at least 150 DPI")

    records = [process_pdf(source_path, args.dpi) for source_path in source_files]
    summary = build_summary(records)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Summary -> {relative_path(SUMMARY_PATH)}")


if __name__ == "__main__":
    main()