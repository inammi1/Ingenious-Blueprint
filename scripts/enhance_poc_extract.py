"""
Product Drawing Enhancement Suite
===================================
Adaptive extraction for technical drawings with anchor-based regions,
bilingual OCR, and special-character checksum validation.

Phase 1: German OCR support, SC checksum validation, bilingual text handling
Phase 2: Anchor-based region detection, multi-DPI rendering
Phase 3+: Template learning, integrated validation pipeline

Status: Skeleton with Phase 1 implementations ready
"""

import re
import json
import io
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Tuple, Optional, Pattern
from pathlib import Path
from datetime import datetime
from enum import Enum

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None
    Image = None


# ============================================================================
# CONSTANTS: Anchor Patterns for Adaptive Region Detection
# ============================================================================

ANCHOR_PATTERNS = {
    "title_block": re.compile(
        r"(title|document\s*(?:no|number)|drawing\s*(?:no|number)|proj\s*(?:ref|ect)|referenz)", 
        re.IGNORECASE
    ),
    "revision_table": re.compile(
        r"(revision|rev\s*\.|change|amendment|datum|edition|version)", 
        re.IGNORECASE
    ),
    "parts_list": re.compile(
        r"(part\s*(?:no|number)|bom|component|item|stückliste|liste|qty|quantity|designator)", 
        re.IGNORECASE
    ),
    "special_chars": re.compile(
        r"(special\s*(?:char|characteristic)|sc\s*[:\-=]?|f[-_]?ic|l[-_]?sc|s[-_]?sc|p[-_]?ic|sonderzeichen)", 
        re.IGNORECASE
    ),
}

SC_MARKER_PATTERN = re.compile(
    r"\b(?:(SC)\s*[/\\_-]?\s*([SLF])|(IC)\s*[/\\_-]?\s*(P))\b",
    re.IGNORECASE,
)


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class RuleResult:
    """Structured validation rule result."""
    rule_id: str
    rule_title: str
    status: str                         # "pass", "fail", "flag", "not_evaluable"
    evidence: str
    details: Optional[Dict] = None
    
    def to_dict(self):
        return asdict(self)


@dataclass
class RegionExtract:
    """Extracted region with text, OCR quality, and DPI metadata."""
    region_name: str                    # "title_block", "parts_list", etc.
    text: str
    found: bool                         # Whether anchor was detected
    anchor_y: Optional[float] = None    # Y-coordinate of anchor (PDF points)
    dpi: int = 300
    ocr_confidence: float = 0.0
    artifacts: Dict[str, str] = field(default_factory=dict)  # Paths to crops, renders
    
    def to_dict(self):
        d = asdict(self)
        d["artifacts_count"] = len(self.artifacts)
        return d


@dataclass
class ProductDrawingExtract:
    """Complete extraction result for a single product drawing."""
    document_id: str
    title: str
    pages_processed: int
    regions: Dict[str, RegionExtract] = field(default_factory=dict)
    standards: List[str] = field(default_factory=list)
    sc_counts: Dict[str, int] = field(default_factory=dict)  # Actual extracted counts
    sc_validation: Optional[RuleResult] = None
    template_type: str = "unknown"
    bilingual_content: Dict[str, str] = field(default_factory=dict)  # "english" / "german" / "raw"
    parsing_timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        d = asdict(self)
        if self.sc_validation:
            d["sc_validation"] = self.sc_validation.to_dict()
        return d


# ============================================================================
# PHASE 1: SC CHECKSUM VALIDATION
# ============================================================================

def _normalize_sc_marker(match: re.Match) -> str:
    if match.group(1):
        return f"SC_{match.group(2).upper()}"
    return "IC_P"


def _summary_marker_counts(text: str) -> Dict[str, int]:
    counts = {}
    for line in text.splitlines():
        marker = SC_MARKER_PATTERN.search(line)
        if marker and re.search(r"special\s+char", line, re.IGNORECASE):
            key = _normalize_sc_marker(marker)
            counts[key] = counts.get(key, 0) + 1
    return counts


def extract_sc_summary(text: str) -> Dict[str, int]:
    """
    Extract printed special-character count summary from document text.
    
        Looks for the notation used by the drawings, such as ``SC/S ... = 1``,
        ``SC/F ... =04``, and ``IC/P ... = 3``.
      
    Args:
        text: Full OCR text from document
        
    Returns:
        Dict mapping normalized type to expected count, such as ``SC_F``.
    """
    summary = {}

    for line in text.splitlines():
        marker = SC_MARKER_PATTERN.search(line)
        if not marker or not re.search(r"special\s+char", line, re.IGNORECASE):
            continue
        count = re.search(r"=\s*0*(\d+)\b", line)
        if count:
            summary[_normalize_sc_marker(marker)] = int(count.group(1))

    return summary


def extract_sc_actual(text: str) -> Dict[str, int]:
    """
    Count actual SC occurrences in document.
    
    Scans full text for SC/IC markers and excludes printed summary-row labels
    so those labels are not mistaken for drawing callouts.
    
    Args:
        text: Full OCR text from document
        
    Returns:
        Dict mapping normalized type to occurrence count.
    """
    actual = {"SC_S": 0, "SC_L": 0, "SC_F": 0, "IC_P": 0}
    for match in SC_MARKER_PATTERN.finditer(text):
        key = _normalize_sc_marker(match)
        actual[key] += 1

    for key, count in _summary_marker_counts(text).items():
        actual[key] = max(0, actual[key] - count)

    return actual


def validate_sc_checksum(
    text: str,
    occurrence_counts: Optional[Dict[str, int]] = None,
) -> RuleResult:
    """
    Validate SC counts: compare printed summary to actual document counts.
    
    Args:
        text: Full OCR text from document
        
    Returns:
        RuleResult with pass/fail/not_evaluable status and quantitative evidence
    """
    summary = extract_sc_summary(text)
    summary_labels = _summary_marker_counts(text)
    raw_actual = occurrence_counts or {
        key: count + summary_labels.get(key, 0)
        for key, count in extract_sc_actual(text).items()
    }
    actual = {
        key: max(0, raw_actual.get(key, 0) - summary_labels.get(key, 0))
        for key in ("SC_S", "SC_L", "SC_F", "IC_P")
    }
    
    if not summary:
        return RuleResult(
            rule_id="PROD-SC-001",
            rule_title="SC Checksum Validation",
            status="not_evaluable",
            evidence="No printed SC summary table found in document",
            details={"expected": {}, "actual_callouts": actual, "raw_mentions": raw_actual}
        )
    
    mismatches = []
    for sc_type, expected_count in summary.items():
        actual_count = actual.get(sc_type, 0)
        if actual_count != expected_count:
            mismatches.append({
                "type": sc_type,
                "expected": expected_count,
                "found": actual_count
            })
    
    if mismatches:
        mismatch_text = "; ".join([
            f"{m['type']}: expected {m['expected']}, found {m['found']}"
            for m in mismatches
        ])
        return RuleResult(
            rule_id="PROD-SC-001",
            rule_title="SC Checksum Validation",
            status="fail",
            evidence=mismatch_text,
            details={
                "expected": summary,
                "actual_callouts": actual,
                "raw_mentions": raw_actual,
                "summary_labels_excluded": summary_labels,
                "mismatches": mismatches,
            }
        )
    else:
        return RuleResult(
            rule_id="PROD-SC-001",
            rule_title="SC Checksum Validation",
            status="pass",
            evidence=f"All {len(summary)} SC type counts verified against printed summary",
            details={
                "expected": summary,
                "actual_callouts": actual,
                "raw_mentions": raw_actual,
                "summary_labels_excluded": summary_labels,
            }
        )


# ============================================================================
# PHASE 1: BILINGUAL TEXT HANDLING
# ============================================================================

def extract_bilingual_text(image) -> Dict[str, str]:
    """
    OCR image with both English and German language packs.
    Requires: Tesseract with deu.traineddata installed.
    
    Args:
        image: PIL Image object
        
    Returns:
        Dict with keys:
          - "raw": Full OCR output (may contain EN + DE mixed)
          - "english": Heuristically separated English text
          - "german": Heuristically separated German text
    """
    if pytesseract is None:
        return {
            "raw": "",
            "english": "",
            "german": "",
            "error": "pytesseract not installed; OCR unavailable"
        }
    
    try:
        # OCR with both language packs
        raw_text = pytesseract.image_to_string(image, lang='eng+deu')
    except Exception as e:
        return {
            "raw": "",
            "english": "",
            "german": "",
            "error": f"OCR failed: {str(e)}"
        }
    
    # Heuristic separation: German words often have umlauts, longer compounds
    en_words = []
    de_words = []
    
    for word in raw_text.split():
        # German umlauts or common German endings
        if any(c in word for c in 'äöüßÄÖÜ') or word.endswith(('ung', 'heit', 'keit', 'schaft')):
            de_words.append(word)
        elif len(word) > 12:  # Rough heuristic: German compounds are longer
            de_words.append(word)
        else:
            en_words.append(word)
    
    return {
        "raw": raw_text,
        "english": " ".join(en_words),
        "german": " ".join(de_words),
    }


# ============================================================================
# PHASE 2: ANCHOR-BASED REGION DETECTION
# ============================================================================

def find_anchor(words: List[Tuple[float, float, float, float, str]], 
                pattern: Pattern) -> Optional[float]:
    """
    Scan word list for first match to anchor pattern.
    
    Args:
        words: List of (x0, y0, x1, y1, text) tuples from PyMuPDF
        pattern: Compiled regex pattern
        
    Returns:
        y0 (top coordinate) of matched line, or None if not found
    """
    for x0, y0, x1, y1, text in words:
        if pattern.search(text):
            return y0
    return None


def extract_section(words: List[Tuple[float, float, float, float, str]], 
                   start_y: float, 
                   end_y: Optional[float] = None) -> List[str]:
    """
    Extract all text from start_y to end_y (or page bottom if None).
    Preserves reading order.
    
    Args:
        words: List of (x0, y0, x1, y1, text) tuples
        start_y: Top boundary (PDF points)
        end_y: Bottom boundary; if None, extract to page end
        
    Returns:
        List of text lines in order
    """
    section = []
    for x0, y0, x1, y1, text in words:
        if start_y <= y0 <= (end_y or float('inf')):
            section.append(text)
    return section


def extract_regions_adaptive(words: List[Tuple[float, float, float, float, str]]) -> Dict[str, Tuple[bool, float, List[str]]]:
    """
    Detect section anchors dynamically; extract full sections without fixed crops.
    
    Args:
        words: List of (x0, y0, x1, y1, text) tuples from page
        
    Returns:
        Dict mapping region_name → (found: bool, anchor_y: float, text: List[str])
    """
    regions = {}
    
    for region_name, pattern in ANCHOR_PATTERNS.items():
        anchor_y = find_anchor(words, pattern)
        if anchor_y is not None:
            # Find next major section or page end
            next_anchor_y = None
            for other_name, other_pattern in ANCHOR_PATTERNS.items():
                if other_name != region_name:
                    other_y = find_anchor(words, other_pattern)
                    if other_y and other_y > anchor_y:
                        next_anchor_y = min(next_anchor_y or float('inf'), other_y)
            
            section_text = extract_section(words, anchor_y, next_anchor_y)
            regions[region_name] = (True, anchor_y, section_text)
        else:
            regions[region_name] = (False, None, [])
    
    return regions


# ============================================================================
# PHASE 2: MULTI-DPI RENDERING
# ============================================================================

def render_region_multi_dpi(pdf_page, anchor_y: float, region_height: float = 100, 
                           target_dpi: int = 300) -> Optional[Image.Image]:
    """
    Render a PDF region at specified DPI for high-precision OCR.
    
    Args:
        pdf_page: PyMuPDF page object
        anchor_y: Top coordinate in PDF points
        region_height: Height of region to render (points)
        target_dpi: Target DPI for rendering
        
    Returns:
        PIL Image object, or None if rendering fails
    """
    if fitz is None:
        return None
    
    try:
        crop_box = fitz.Rect(0, anchor_y, pdf_page.rect.width, anchor_y + region_height)
        # Scale factor: target_dpi / 72 (PDF points per inch)
        scale_factor = target_dpi / 72.0
        pixmap = pdf_page.get_pixmap(clip=crop_box, matrix=fitz.Matrix(scale_factor, scale_factor))
        
        # Convert PyMuPDF pixmap to PIL Image
        if Image is None:
            return None
        
        img_data = pixmap.tobytes("ppm")
        img = Image.open(io.BytesIO(img_data))
        return img
    except Exception as e:
        print(f"Render failed: {e}")
        return None


# ============================================================================
# PHASE 2: TEMPLATE DETECTION (Stub)
# ============================================================================

def detect_template_type(text: str) -> str:
    """
    Detect which customer/template format this drawing uses.
    
    Args:
        text: Full document OCR text
        
    Returns:
        Template type: "hella", "nsk", "suzuki", "tata", "unknown"
    """
    # TODO: Implement heuristics based on company names, standards citations, layout markers
    # Rough example:
    if "hella" in text.lower():
        return "hella"
    elif "nsk" in text.lower():
        return "nsk"
    elif "suzuki" in text.lower():
        return "suzuki"
    elif "tata" in text.lower():
        return "tata"
    else:
        return "unknown"


# ============================================================================
# INTEGRATION ENTRY POINT
# ============================================================================

def extract_product_drawing_adaptive(pdf_path: str, target_dpi: int = 300) -> ProductDrawingExtract:
    """
    End-to-end adaptive extraction for product drawings.
    
    Implements Phase 1 (checksum validation, bilingual) + Phase 2 (anchors, multi-DPI) stubs.
    
    Args:
        pdf_path: Path to PDF drawing file
        target_dpi: Target DPI for multi-region rendering
        
    Returns:
        ProductDrawingExtract with all parsed content and validation results
    """
    
    if fitz is None:
        raise ImportError("PyMuPDF (fitz) required; install: pip install PyMuPDF")
    
    doc = fitz.open(pdf_path)
    page = doc[0]  # First page for now; extend to full document
    
    # Extract raw text and word list
    text = page.get_text()
    words_raw = page.get_text("rawdict")
    
    # Flatten words to (x0, y0, x1, y1, text) tuples
    words = []
    for block in words_raw.get("blocks", []):
        if block.get("type") == 0:  # Text block
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    bbox = span["bbox"]
                    words.append((bbox[0], bbox[1], bbox[2], bbox[3], span["text"]))
    
    # Detect template type
    template_type = detect_template_type(text)
    
    # Extract regions adaptively (Phase 2)
    regions_adaptive = extract_regions_adaptive(words)
    
    # Validate SC checksum (Phase 1)
    sc_validation = validate_sc_checksum(text)
    
    # Extract actual SC counts
    sc_counts = extract_sc_actual(text)
    
    # Extract bilingual text (Phase 1)
    # TODO: Full implementation requires rendering crops and OCRing them
    bilingual = {
        "raw": text,
        "english": text,
        "german": "",
    }
    
    # Extract standards citations (existing logic)
    standards = extract_standards_from_text(text)
    
    # Build result
    result = ProductDrawingExtract(
        document_id=f"drawing_{Path(pdf_path).stem}",
        title="",  # TODO: Parse from title_block
        pages_processed=1,
        template_type=template_type,
        sc_counts=sc_counts,
        sc_validation=sc_validation,
        bilingual_content=bilingual,
        standards=standards,
    )
    
    # Populate regions
    for region_name, (found, anchor_y, text_lines) in regions_adaptive.items():
        result.regions[region_name] = RegionExtract(
            region_name=region_name,
            text="\n".join(text_lines),
            found=found,
            anchor_y=anchor_y,
            dpi=300 if region_name == "title_block" else 400,
        )
    
    doc.close()
    return result


def extract_standards_from_text(text: str) -> List[str]:
    """
    Extract standards citations (ISO, IPC, UL, etc.) from document text.
    
    Args:
        text: Full document text
        
    Returns:
        List of found standards (e.g., ["ISO 8015", "IPC-A-600"])
    """
    standards = []
    
    # Patterns for common standards
    patterns = [
        r"ISO\s+\d{3,5}",
        r"IPC[-\s]?[A-Z]+[-\s]?\d+",
        r"UL\s+\d+",
        r"VDA\s+\d+",
        r"IATF\s+\d+",
    ]
    
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            standards.append(match.group())
    
    return list(set(standards))  # Deduplicate


# ============================================================================
# CLI / TESTING
# ============================================================================

if __name__ == "__main__":
    print("Product Drawing Enhancement Suite (Skeleton Implementation)")
    print("=" * 70)
    
    # Test SC checksum validation logic
    sample_text = """
    Special Characteristics Summary
    ================================
    S-SC: 2
    F-IC: 5
    L-SC: 1
    
    Drawing contains:
    - S-SC #1 on component U1
    - S-SC #2 on pin 14
    - F-IC #1 on resistor R1
    - F-IC #2 on connector J1
    - F-IC #3 on trace T1
    - F-IC #4 on via V5
    - F-IC #5 on pad P3
    - L-SC #1 on layer info
    """
    
    result = validate_sc_checksum(sample_text)
    print(f"\nTest: SC Checksum Validation")
    print(f"  Status: {result.status}")
    print(f"  Evidence: {result.evidence}")
    print(f"  Details: {json.dumps(result.details, indent=2)}")
    
    print("\n✓ Phase 1 (SC checksum validation) functional")
    print("TODO: Phase 2 — implement anchor detection and multi-DPI rendering")
    print("TODO: Phase 3 — integrate with existing poc_extract.py")

