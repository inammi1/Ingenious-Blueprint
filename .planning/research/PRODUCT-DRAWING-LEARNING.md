# Product Drawing Layout Learning & Validation

**Status:** Infrastructure research for product-drawing extraction tier-2 improvements  
**Scope:** Template region detection, special-character checksum validation  
**Target:** Robust extraction across different customer drawing templates

---

## 1. Current State (POC Analysis)

### Existing Extraction Logic
The `scripts/poc_extract.py` uses **fixed fractional crop regions** for three areas:

```python
REGIONS = {
    "title_block": (0.0, 0.0, 1.0, 0.2),      # Top 20% of page
    "revision_compliance": (0.75, 0.8, 1.0, 1.0), # Bottom-right 25%×20%
    "parts_list": (0.0, 0.5, 0.3, 1.0),       # Bottom-left 30%×50%
}
```

### Problem: Template Variance
- **Hella corporate template** — Title block at top (consistent), but revision table position varies by form type
- **Customer variants** — NSK, Suzuki, TATA each have different layouts; fixed regions miss relevant content or capture adjacent unrelated tables
- **Bilingual OCR** — German text requires language pack; Tesseract 5.x without `deu.traineddata` returns garbage for bilingual fields

### Findings from 4 Real Drawings
1. **Title block parsing** — Succeeded on 1/4, partial on 2/4, noisy on 1/4 (heatsink: "Size x [ym]" false positive)
2. **Revision table** — Present but position varies; fixed crop misses entries or captures unrelated rows
3. **Parts list** — When present, layout varies significantly (3-column vs. table vs. unstructured)
4. **SC/special-char keywords** — Detected well (14 standards codes on heatsink), but count validation missing (printed table says "SC=5" but OCR found "SC=3"; no cross-check)

---

## 2. Solution Path 1: Layout-Aware Anchor Detection

### Concept
Instead of fixed fractional regions, **learn anchor keywords** that reliably mark section boundaries:

```
Title Block: Begins with "Title:" or "Document No.:" or bilingual equivalents
Revision Table: Begins with table header row ("Rev", "Datum", "Issue", ...)
Parts List: Begins with "Part No." or "BOM" or table header with "Qty"/"Value"
Special Characteristics: Marked by printed header "SC", "F-IC", "L-SC", etc.
```

### Anchor-Based Crop Algorithm
1. **Scan page top-to-bottom** for anchor keywords (case-insensitive, partial match)
2. **Estimate section bounds** — from anchor row to next major anchor or page end
3. **Extract full section** — no fixed fractional region; capture all content under section header
4. **Fallback to OCR confidence** — If OCR found keyword, confidence ≥ high enough to trust the region

### Implementation Sketch
```python
import re
from typing import Tuple, List

ANCHOR_PATTERNS = {
    "title_block": re.compile(r"(title|document\s*no|drawing\s*no|proj\s*ref)", re.I),
    "revision_table": re.compile(r"(revision|rev|change|amendment|datum)", re.I),
    "parts_list": re.compile(r"(part\s*no|bom|component|item|qty)", re.I),
    "special_chars": re.compile(r"(special\s*char|sc\s*|f[-_]?ic|l[-_]?sc|p[-_]?ic)", re.I),
}

def find_anchor(words: List[Tuple[float, float, float, float, str]], 
                pattern: re.Pattern) -> Optional[float]:
    """
    Scan word list for first match to anchor pattern.
    Returns y0 (top of matched line) if found, else None.
    """
    for x0, y0, x1, y1, text in words:
        if pattern.search(text):
            return y0  # Found anchor; return top coordinate
    return None

def extract_section(words: List[Tuple[...]], start_y: float, 
                   end_y: Optional[float] = None) -> List[str]:
    """
    Extract all text from start_y to end_y (or page bottom if None).
    Preserves reading order and structure hints from coordinates.
    """
    section = []
    for x0, y0, x1, y1, text in words:
        if start_y <= y0 <= (end_y or float('inf')):
            section.append(text)
    return section

def extract_regions_adaptive(words: List[Tuple[...]]) -> Dict[str, List[str]]:
    """
    Detect section anchors dynamically; extract full sections without fixed crops.
    """
    regions = {}
    
    for section_name, pattern in ANCHOR_PATTERNS.items():
        anchor_y = find_anchor(words, pattern)
        if anchor_y is not None:
            # Find next major section or page end
            next_anchor_y = None
            for other_name, other_pattern in ANCHOR_PATTERNS.items():
                if other_name != section_name:
                    other_y = find_anchor(words, other_pattern)
                    if other_y and other_y > anchor_y:
                        next_anchor_y = min(next_anchor_y or float('inf'), other_y)
            
            regions[section_name] = extract_section(words, anchor_y, next_anchor_y)
    
    return regions
```

### Advantages
- Works across template variants (as long as anchor keywords are consistent)
- Captures full sections without fractional guessing
- Handles bilingual text if keywords present in either language
- Degrades gracefully (missing anchor → skip section, not false positive)

### Limitations
- Anchor keywords must be printed in the template (not just in corporate docs)
- Still requires OCR; language packs needed for German
- Table structure parsing still heuristic-based (unclear whether list or grid)

---

## 3. Solution Path 2: SC/Special-Char Checksum Validation

### Problem
Drawings often have a **printed summary** that counts special characteristics:
```
Special Characteristics Summary:
  S-SC: 2
  F-IC: 5
  L-SC: 1
  P-IC: 3
```

The extracted counts rarely match. Why?
1. OCR misses small/rotated text
2. Boundaries confusion (is this row part of parts list or SC section?)
3. Multi-line entries split incorrectly
4. Abbreviation variants (SC vs. S-C vs. SCharacteristic)

### Validation Strategy: Auto-Checksum

1. **Extract the printed summary** — Scan for "Summary", "Count", "Summary Table" anchor; OCR the row values
2. **Extract actual SC occurrences** — Scan full document for pattern matches (F-IC, L-SC, etc.)
3. **Compare** — If counts disagree, flag and show evidence for human review

```python
def extract_sc_summary(words: List[Tuple[...]]) -> Dict[str, int]:
    """Extract printed special-character counts from summary table."""
    summary = {}
    summary_section = extract_section(
        words, 
        find_anchor(words, re.compile(r"summary", re.I))
    )
    
    for line in summary_section:
        # Try to parse "S-SC: 2" or "F-IC 5" or "L-SC=1"
        match = re.search(r"([A-Z][-_]?(?:SC|IC))[:\s=]*(\d+)", line, re.I)
        if match:
            sc_type = match.group(1).upper()
            count = int(match.group(2))
            summary[sc_type] = count
    
    return summary

def extract_sc_actual(words: List[Tuple[...]]) -> Dict[str, int]:
    """Count actual SC occurrences in document (not from summary table)."""
    actual = {}
    SC_PATTERN = re.compile(r"\b([A-Z])[-_]?(SC|IC)\b", re.I)
    
    for _, _, _, _, text in words:
        for match in SC_PATTERN.finditer(text):
            sc_type = (match.group(1) + "-" + match.group(2)).upper()
            actual[sc_type] = actual.get(sc_type, 0) + 1
    
    return actual

def validate_sc_checksum(words: List[Tuple[...]]) -> RuleResult:
    """Compare printed SC summary to actual SC counts in document."""
    summary = extract_sc_summary(words)
    actual = extract_sc_actual(words)
    
    if not summary:
        return rule_result(
            "PROD-SC-001",
            "SC Checksum Validation",
            "not_evaluable",
            "No printed SC summary table found; skipping validation"
        )
    
    mismatches = []
    for sc_type, expected_count in summary.items():
        actual_count = actual.get(sc_type, 0)
        if actual_count != expected_count:
            mismatches.append(f"{sc_type}: expected {expected_count}, found {actual_count}")
    
    if mismatches:
        return rule_result(
            "PROD-SC-001",
            "SC Checksum Validation",
            "fail",
            "; ".join(mismatches),
            {"details": {"expected": summary, "actual": actual}}
        )
    else:
        return rule_result(
            "PROD-SC-001",
            "SC Checksum Validation",
            "pass",
            f"All {len(summary)} SC type counts verified"
        )
```

### Advantages
- Automatic verification against drawing's own printed claim
- Catches OCR errors and extraction boundary issues
- Provides quantitative evidence for human review

### Limitations
- Requires printed summary table (not all drawings have one)
- Still OCR-dependent for count extraction
- Doesn't validate whether counts are **correct**; only that they're **consistent**

---

## 4. Solution Path 3: Multi-Resolution Region Crops

### Concept
Different sections of technical drawings have different resolution requirements:
- **Title block** — Large text, needs 300 DPI minimum
- **Parts table** — Small text, needs 400+ DPI; may have tiny component refs like "DMC1" or "1/2W"
- **Revision table** — Tiny cells; needs 400-600 DPI for reliable OCR
- **SC summary** — Compact notation (e.g., "S-SC: 2"); needs 500+ DPI

### Multi-DPI Rendering Strategy
```python
def extract_regions_multi_dpi(pdf_page, words: List[Tuple[...]]) -> Dict[str, Dict]:
    """
    Extract each region at appropriate DPI for reliable OCR.
    """
    regions = {}
    
    # Title block: 300 DPI (large text, metadata)
    title_y = find_anchor(words, ANCHOR_PATTERNS["title_block"])
    if title_y:
        crop_box = (0, title_y, pdf_page.rect.width, title_y + 100)  # Adjust height
        title_img = pdf_page.get_pixmap(clip=crop_box, matrix=fitz.Matrix(300/72, 300/72))
        regions["title_block"] = {
            "image": title_img,
            "dpi": 300,
            "ocr_text": pytesseract.image_to_string(title_img)
        }
    
    # Revision table: 500 DPI (small text, tight spacing)
    rev_y = find_anchor(words, ANCHOR_PATTERNS["revision_table"])
    if rev_y:
        crop_box = (..., rev_y, ...)
        rev_img = pdf_page.get_pixmap(clip=crop_box, matrix=fitz.Matrix(500/72, 500/72))
        regions["revision_table"] = {
            "image": rev_img,
            "dpi": 500,
            "ocr_text": pytesseract.image_to_string(rev_img)
        }
    
    # Parts list: 400 DPI (component refs, values)
    parts_y = find_anchor(words, ANCHOR_PATTERNS["parts_list"])
    if parts_y:
        crop_box = (..., parts_y, ...)
        parts_img = pdf_page.get_pixmap(clip=crop_box, matrix=fitz.Matrix(400/72, 400/72))
        regions["parts_list"] = {
            "image": parts_img,
            "dpi": 400,
            "ocr_text": pytesseract.image_to_string(parts_img)
        }
    
    # SC summary: 500+ DPI (compact notation)
    sc_y = find_anchor(words, ANCHOR_PATTERNS["special_chars"])
    if sc_y:
        crop_box = (..., sc_y, ...)
        sc_img = pdf_page.get_pixmap(clip=crop_box, matrix=fitz.Matrix(500/72, 500/72))
        regions["special_chars"] = {
            "image": sc_img,
            "dpi": 500,
            "ocr_text": pytesseract.image_to_string(sc_img)
        }
    
    return regions
```

### Advantages
- High-DPI crops improve OCR accuracy for small text
- Adaptive resolution saves processing (large text stays at 300 DPI)
- Evidence crops can be saved separately for visual review

### Limitations
- Increases compute time (multiple rendering passes)
- Requires tuning DPI thresholds per template type
- Still can't fix fundamental layout variance (if section is completely missing or relocated)

---

## 5. Bilingual OCR: German Language Support

### Current Issue
Tesseract 5.x without `deu.traineddata` cannot parse German text. Results:
```
OCR Input (German):  "Seitenwahl und Lage"
OCR Output (no deu):  "Seitenwahl und LKige" (garbage)
```

### Solution: Install German Language Pack
```bash
# Download German trained data for Tesseract
wget -O deu.traineddata https://github.com/UB-Mannheim/tesseract/raw/master/tessdata_fast/deu.traineddata
cp deu.traineddata /path/to/tesseract/tessdata/

# Or use apt/brew on Linux/Mac
apt-get install tesseract-ocr-deu  # Debian/Ubuntu
brew install tesseract-lang        # macOS (includes deu)

# Verify
tesseract --list-langs | grep deu  # Should print "deu"
```

### Bilingual Parsing Strategy
```python
import pytesseract

def extract_bilingual_text(image) -> str:
    """OCR with both English and German language packs."""
    # Tesseract automatically handles language mixing if both are available
    text = pytesseract.image_to_string(image, lang='eng+deu')
    return text

def clean_bilingual_text(text: str) -> Dict[str, str]:
    """Separate English and German content heuristically."""
    # Simple heuristic: German words are longer, use umlauts, etc.
    en_words = []
    de_words = []
    
    for word in text.split():
        if any(c in word for c in 'äöüßÄÖÜ'):  # German umlauts
            de_words.append(word)
        elif len(word) > 10:  # Rough heuristic (German compounds)
            de_words.append(word)
        else:
            en_words.append(word)
    
    return {
        "english": " ".join(en_words),
        "german": " ".join(de_words),
        "raw": text
    }
```

### Install in Python venv
```bash
# Activate venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\Activate.ps1 # Windows

# Install Tesseract system package (if not already present)
apt-get install tesseract-ocr tesseract-ocr-deu  # Debian/Ubuntu
brew install tesseract tesseract-lang            # macOS

# Or download trained data directly
cd /path/to/tesseract/tessdata
wget https://github.com/UB-Mannheim/tesseract/raw/master/tessdata_fast/deu.traineddata
```

### Acceptance Criteria
✓ German text parsed correctly (verify on Hella bilingual drawings)  
✓ Bilingual fields separated into EN/DE components (optional but useful)  
✓ OCR confidence scores computed for downstream filtering  

---

## 6. Integrated Product-Drawing Extraction Flow

### Refactored Pipeline
```python
def extract_product_drawing_adaptive(pdf_path: str, template_type: Optional[str] = None) -> Dict:
    """
    Adaptive extraction for product drawings with layout learning.
    """
    doc = fitz.open(pdf_path)
    page = doc[0]  # First page (multi-page handling: loop over doc)
    
    # Step 1: Extract raw text and words
    text = page.get_text()
    words = page.get_text("rawdict")["blocks"]
    
    # Step 2: Detect template type (optional; can be passed in)
    if template_type is None:
        template_type = detect_template(text)  # "hella" | "nsk" | "suzuki" | "unknown"
    
    # Step 3: Find anchor keywords for sections (adaptive)
    regions_adaptive = extract_regions_adaptive(words)
    
    # Step 4: Render each region at appropriate DPI and OCR
    regions_rendered = extract_regions_multi_dpi(page, words)
    
    # Step 5: Parse extracted text by section
    title_block = parse_title_block(regions_rendered["title_block"]["ocr_text"])
    parts_list = parse_parts_list(regions_rendered["parts_list"]["ocr_text"])
    revision_table = parse_revision_table(regions_rendered["revision_table"]["ocr_text"])
    standards = extract_standards(text)
    
    # Step 6: Validate SC checksum
    sc_validation = validate_sc_checksum(words)
    
    # Step 7: Return structured record
    return {
        "document_id": title_block.get("document_no", "unknown"),
        "title": title_block.get("title", ""),
        "parts_list": parts_list,
        "revision_table": revision_table,
        "standards": standards,
        "validation": {
            "sc_checksum": sc_validation,
            "template_type": template_type
        },
        "artifacts": {
            "title_block_crop": "...",
            "parts_list_crop": "...",
            "revision_table_crop": "..."
        }
    }
```

---

## 7. Improvements Summary Table

| Improvement | Current | Proposed | Effort | Impact |
|-------------|---------|----------|--------|--------|
| **Anchor-based regions** | Fixed %, misses boundaries | Keyword-based, adaptive | Low | Medium |
| **Bilingual OCR** | English only, German noise | Add `deu.traineddata` | Very Low | High |
| **Multi-DPI crops** | 300 DPI all sections | 300-600 DPI per section | Medium | High |
| **SC Checksum** | No validation | Compare to printed table | Low | High |
| **Template detection** | None | Auto-classify Hella/NSK/etc. | Medium | Low |
| **Layout learning** | Hardcoded regions | Learn from samples | High | Medium |

---

## 8. Phased Rollout

### Phase 1: Quick Wins (Week 1)
- ✓ Install German language pack (`deu.traineddata`)
- ✓ Add bilingual OCR to existing poc_extract.py
- ✓ Implement SC checksum validation rule
- **Impact:** Reduce German OCR noise; auto-verify counts

### Phase 2: Adaptive Detection (Week 2)
- ✓ Implement anchor-based region detection
- ✓ Fallback to fixed regions if anchors fail
- ✓ Test on all 4 real drawings
- **Impact:** Handle template variance without manual tuning

### Phase 3: High-Precision Crops (Week 2-3)
- ✓ Multi-DPI rendering per section
- ✓ Render evidence crops at 400-600 DPI
- ✓ Save crops alongside OCR text
- **Impact:** Improve small-text accuracy; visual traceability

### Phase 4: Learning & Adaptation (Week 3-4, Stretch)
- Template type auto-detection
- Per-customer extraction profiles (learned from samples)
- Continuous validation feedback loop

---

## 9. Testing & Validation

### Test Dataset: 4 Real Hella Drawings
1. **DC-DC Converter (Suzuki)** — Bilingual, standard layout, SC summary present
2. **NSK Heatsink (~40 views)** — Complex, multi-page, layout variance
3. **DC-DC Variant** — Near-duplicate; validates parsing consistency
4. **TATA M6 (Quotation)** — Different form type; non-standard sections

### Validation Checklist
- [ ] Title block extracted correctly on all 4 (field parsing 100%)
- [ ] Revision table parsed without boundary errors (all rows captured)
- [ ] Parts list boundaries accurate (no capture of adjacent sections)
- [ ] SC counts match printed summary (if summary present)
- [ ] German text decoded (no garbage output)
- [ ] Evidence crops saved and visually correct
- [ ] All regions extracted even if layout varies

---

## 10. Known Limitations & Mitigations

| Limitation | Reason | Mitigation |
|-----------|--------|-----------|
| Handwritten annotations | Not OCR'd | Flag regions with low confidence; manual review |
| Rotated/skewed text | Tesseract struggles | Add deskew preprocessing (cv2.getRotationMatrix2D) |
| Overlapping text layers | PDF rendering order | Sort words by (y, x) before parsing |
| Table cell parsing | Tables not explicitly marked | Use word bounding box clustering (DBSCAN) to infer grid |
| Foreign text (Japanese, Chinese) | Limited training data | Detect language; skip or fallback |

---

**Next:** Implement Phase 1 improvements (German OCR + SC checksum) on existing 4-drawing dataset.
