# Project State

## Status
Initialized for first-pass project framing and roadmap creation.

## Scope
The project focuses on AI-assisted automotive drawing interpretation, engineering data extraction, critical characteristic detection, memory mapping, and controlled-document generation.

## Current Memory
- Product domain: automotive engineering drawing intelligence
- Primary input types: PDF and TIFF/TIF drawings
- Core challenge: high-accuracy technical text, view, and standard interpretation
- Main deliverables: structured extraction, critical dimension flagging, memory graph, and template output
- Standards emphasis: ISO, JASO, GD&T, special characteristics, certification references

## Training Data Reviewed
4 real Hella GmbH & Co. KGaA supplier drawings provided by user under `data/training data/fwdrawing.zip`, extracted and copied into `data/drawings/raw/` with PNG previews in `data/drawings/processed/previews/`:
1. Suzuki/Maruti-specific DC-DC converter drawing
2. NSK CEPS A3W3 heatsink drawing (complex, ~40 views)
3. Near-duplicate DC-DC converter customer variant
4. TATA M6 intelligent battery sensor (quotation drawing)

All four were visually reviewed in detail. Findings grounded the schema in `.planning/research/DRAWING-SCHEMA.json` and were appended to `.planning/research/DOMAIN-RESEARCH.md` (see "Grounded Findings from Real Sample Drawings"). Confirmed real fields: bilingual title blocks, revision history tables, material tables, datum systems with multi-character datum IDs (U1, W3, Z4), SC/S-SC/L-SC/F-IC/P special characteristic classification with printed summary counts, DMC marking spec blocks, connector/pin tables, and citations to ISO 8015/14405/11469/8062, Hella HN-series norms, VDG-P202, VDA 19, REACH/ELV/IMDS.

Note: this is real, apparently proprietary supplier/OEM drawing data (Hella/Suzuki/NSK/TATA) — treat as confidential; do not transmit externally beyond this workspace's intended use.

## POC Extraction Run (completed)
Ran `scripts/poc_extract.py` (Tesseract 5.5.3, English only — no `deu.traineddata` installed locally) against all 4 raw drawings. Outputs:
- `memory/drawing_graph/<drawing_id>.json` — per-drawing structured record
- `memory/project_summary/PROJECT-SUMMARY.json` — cross-drawing rollup
- `data/drawings/processed/view_snips/<drawing_id>/{title_block,revision_compliance,parts_list}.png` — on-demand view crops
- `data/drawings/processed/ocr_text/<drawing_id>/*.txt` — raw OCR text per region (traceability)

Results (evidence-based, from actual run output):
- Standards + SC/F-SC/L-SC/S-IC/P keyword detection worked well across all 4 drawings (e.g. heatsink drawing: 14 standards codes incl. ISO 8015, ISO 14405, VDA 19, VDG-P202, HN-series; SC_F=18, SC_L=1, IC_P=4).
- Title-block regex field parsing (title/document_no) succeeded fully on 1 of 4 drawings, partially on 2, and picked up noise on 1 (heatsink title field matched wrong text "Size x [ym]" — needs per-template region tuning).
- Root cause of partial misses: bilingual (EN/DE) OCR noise, corporate template layout varies enough that fixed fractional crop regions catch adjacent unrelated table rows, and no German language pack installed (bilingual notes not reliably parsed).
- Known limitation: this is regex-based POC parsing on raw Tesseract output, not a production-grade layout-aware extractor. Do not treat field values as verified without human review.

## PCB Layout Training Run (completed)

Processed the 3 PCB layout PDFs added under `data/training data/` with `scripts/extract_layout_drawings.py`:

1. `15007E_ADT.pdf` — top assembly drawing, 361 unique references
2. `15007E_ADB.pdf` — bottom assembly drawing, 688 unique references including 375 test points
3. `15007E_--_LPL.pdf` — 13-sheet package: 7 copper plots, 3 component-placement plots, and 3 assembly plots

**Extraction Results:**
- 15 pages processed using native PDF vector text/coordinates (no OCR needed; all pages are vector exports with zero raster images)
- 15 full-page previews rendered at 300 DPI for visual evidence
- 31 embedded text extracts (raw page text + header/footer/marking crops)
- 3 per-drawing graph JSON records with complete reference inventories and metadata
- Cross-sheet consistency validation: **7 pass, 1 not_evaluable** (standards compliance not evaluable per design)

**Validation Rules Results:**
- `LAY-PKG-001`: Package completeness ✓ pass
- `LAY-LAYER-001`: Layer order and mirror states ✓ pass
- `LAY-MIRROR-001`: Mirrored sheets preserve inventory ✓ pass
- `LAY-XDOC-001`: ADT/ADB-to-LPL reference parity ✓ pass
- `LAY-MARK-001`: Side-specific DMC markers present ✓ pass
- `LAY-META-001`: Export metadata consistency ✓ pass
- `LAY-DATA-001`: All sheets retain native vector evidence ✓ pass
- `LAY-STD-001`: Standards compliance ⊘ not_evaluable (requires controlled requirements and native CAM data)

**Key Documentation:**
- Schema: `.planning/research/LAYOUT-DRAWING-SCHEMA.json` — field-level contract for PDFs and extensible CAM/CAD/netlist data
- Research: `.planning/research/LAYOUT-DRAWING-RESEARCH.md` — 12 immediately testable rules, 12 deeper rules requiring CAM/BOM/netlist, standards map (IPC/IEC/ISO/UL/automotive), dataset annotation guidelines, and training use cases
- Extracts: `memory/drawing_graph/{15007E_ADT, 15007E_ADB, 15007E_--_LPL}.json` — complete per-page reference inventories and metadata
- Summary: `memory/project_summary/LAYOUT-PROJECT-SUMMARY.json` — physical assembly inventory counts and validation results

No explicit IPC/IEC/ISO/UL standard citations, controlled title block, BOM, net names, stack-up, drill legend, or revision table occur in these PDFs. Applicable standards and rules are documented separately; absence from the plot must not be interpreted as noncompliance. The field contract is `.planning/research/LAYOUT-DRAWING-SCHEMA.json`.

## Next Recommended Step (updated)
For product drawings: add `deu.traineddata` for bilingual OCR, replace fixed fractional crop regions with a layout-detection model (or template-matched anchors per customer format), and validate SC/F-SC/L-SC/S counts against the drawing's own printed summary table as an automatic checksum.

For PCB layouts: ingest native Gerber X2/X3 plus Gerber Job or IPC-2581/ODB++, drill/route data, IPC-D-356 or CAD netlist, BOM, centroid, stack-up/impedance/fabrication notes, schematic, and customer design-rule files. Those sources are required for reliable connectivity, dimensions, trace/spacing, via, impedance, creepage, DFM, DFT, and compliance checks that cannot be proven from plot PDFs alone.

## Active Workstreams (Parallel Execution)

### Workstream 1: PCB Layout Engineering Rules (Tier-2)
**Status:** Specification research complete; parser infrastructure ready  
**Scope:** 12 CAM-requiring validation rules (trace width/spacing, impedance, DFT, DFM, thermal)  
**Data inputs required:** Gerber X2/X3, IPC-D-356, BOM, centroid, stack-up, schematic  

**Core files:**
- .planning/research/GERBER-CAM-PARSER-SPEC.md � 350+ line specification with data models, parser architecture, 12-rule taxonomy
- scripts/parse_cam_data.py � Skeletal parser module with data classes and stub functions:
  - Gerber X2/X3 tokenizer (phase 2)
  - IPC-D-356 netlist parser (phase 2)
  - BOM/centroid CSV loaders (phase 2)
  - Stack-up & impedance table parser (phase 2)
  - 12-rule validation engines (phase 2)

**Phase 1 deliverables (completed this session):**
- ? Comprehensive specification with formal data model (Aperture, GerberFile, TestPoint, IPCDNetlist, etc.)
- ? Rule taxonomy: LAY-GEOM-001 through LAY-BOARD-001 with input requirements documented
- ? Parser skeleton with dataclass definitions and type hints
- ? CAM integration entry point (analyze_pcb_layout function stub)

**Next actions:**
1. Obtain sample Gerber X2/X3 + Gerber Job files for 15007E board (if available)
2. Implement GerberX2Parser.parse() with format detection, aperture catalog, element extraction
3. Implement IPCDParser.parse() and BOMParser.parse() with CSV variants
4. Implement 12-rule engines (geometry, signal, power, DFT, assembly)
5. Validate against 15007E real data; generate compliance report

**Not started (future):** ODB++/IPC-2581 parsers (fallback), schematic net-list ERC

---

### Workstream 2: Product Drawing Adaptive Extraction (Tier-2)
**Status:** SC checksum integration complete; layout detection remains next  
**Scope:** SC checksum validation first, then anchor-based regions and multi-DPI crops; German OCR deferred  
**Data:** 4 real Hella/Suzuki/NSK/TATA drawings (existing dataset)  

**Core files:**
- `.planning/research/PRODUCT-DRAWING-LEARNING.md` - extraction and validation research
- `scripts/enhance_poc_extract.py` - normalized SC parsing and checksum validation helpers
- `scripts/poc_extract.py` - production POC integration and summary aggregation
- `tests/test_enhance_poc_extract.py` - checksum regression coverage

**SC checksum results (completed):**
- Normalizes the drawing notation `SC/S`, `SC/L`, `SC/F`, and `IC/P` to the existing graph keys
- Excludes printed summary-row labels from actual callout totals
- Persists `PROD-SC-001` evidence in each drawing graph and `PROJECT-SUMMARY.json`
- Suzuki sample: fail (`SC_L` expected 8, extracted 3); `SC_F` matched 4
- NSK heatsink: fail (`SC_F` expected 46, extracted 17)
- 33570 variant: fail (`SC_L` expected 6, extracted 4; `SC_F` expected 6, extracted 4)
- TATA M6: not_evaluable (no readable printed SC summary)
- Validation: 8 focused tests pass; no Python diagnostics

**Phase 2 (in progress):**
- Replace fixed crop regions with layout-aware detection
- Preserve fixed regions as fallback until accuracy is proven across all four templates
- Add multi-DPI rendering for small revision and parts-list text

**Phase 3 (future):**
- Template type auto-detection (detect_template_type stub present)
- Per-customer extraction profiles
- German OCR language support (explicitly deferred)

**Next actions:**
1. Implement and benchmark layout-aware region detection on the four drawings
2. Add multi-DPI rendering for revision and parts-list regions
3. Compare adaptive extraction against the fixed-region baseline

**Integration with existing work:**
- `poc_extract.py` now calls `validate_sc_checksum()` for every drawing
- Preserve existing functionality (fallback to fixed regions if anchors fail)
- Reuse existing standards extraction and parts-list parsing logic

---

## Workstream Coordination
Both workstreams are **independent** and can progress in parallel:
- **PCB Layout:** Requires external data (Gerber/IPC-D-356/BOM files) not yet provided; blocking on data acquisition
- **Product Drawing:** Uses existing 4-drawing dataset; can start immediately with Phase 1 improvements

**Cross-stream integration (future):** Unified extraction framework with domain router (PCB vs. mechanical) and combined schema (planned for next milestone).

## Management Pitch Deck (completed)

Generated an editable 20-slide management pitch aligned to the supplied idea requirements and weighted evaluation criteria:

- `exports/Ingenious_Blueprint_Management_Pitch.pptx` - editable presentation
- `exports/Ingenious_Blueprint_Management_Pitch.pdf` - presentation-ready export
- `exports/Ingenious_Blueprint_Pitch_Contact_Sheet.png` - visual review sheet
- `scripts/create_management_pitch_deck.py` - reproducible deck generator

Coverage includes the problem statement, current pain points, proposed AI/GenAI/agentic solution, expected business impact, feasibility and data availability, risks, responsible AI, working POC, workspace architecture, process flow, AI business canvas, research inventory, capabilities, cross-functional use cases, ideation journey, summarized prompt log, roadmap, evaluation alignment, and management ask.

Savings model:

- 15–20 projects/year with 8–10 drawing revisions per project: 120–200 revision reviews/year
- Each function currently spends approximately 3–4 hours per revision review
- Assisted-review assumption: 50% effort reduction, saving 1.5–2 hours per function per review
- Quality Development range: 180–400 hours, INR 0.59M–1.32M, approximately EUR 5.4K–12.0K annually
- Quality Development midpoint: 276 hours, INR 0.91M, approximately EUR 8.2K annually
- Cross-functional scope uses five review functions: Quality, Design, Supplier Quality, Manufacturing, and Document Control
- Cross-functional range: 900–2,000 hours, INR 2.97M–6.60M, approximately EUR 26.9K–59.8K annually
- Cross-functional midpoint: 1,378 hours, INR 4.55M, approximately EUR 41.2K annually
- Rate: INR 3,300/hour; the same rate is an explicit proxy for cross-functional valuation until team-specific rates are available
- Conversion uses ECB 31 August 2026 reference rate of EUR 1 = INR 110.361

All savings are explicitly presented as pilot assumptions and labor-value potential, not booked savings. PowerPoint rendered all 20 slides successfully for visual review.
