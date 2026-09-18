# Ingenious Blueprint: Projects, Drawings, Work Products, and Workflow

**Status:** Repository-grounded inventory  
**Date:** 2026-09-18  
**Source of truth:** `START-HERE.md`, `.planning/STATE.md`, `.planning/v1/SPEC.md`, `.planning/v1/PLAN.md`

## 1. Projects and source drawing sets

The repository currently contains seven source drawing files. These are proprietary engineering assets and must remain private.

| Project / drawing identifier | Engineering subject | Source files | Current role or interpretation |
|---|---|---|---|
| `1 - 10003825889_D11_001_C_SAMPLE_SUZUKI_SPECIFIC_DRAWING_DC_DC_V_04_active` | Suzuki/Maruti-specific DC-DC converter | `data/drawings/raw/1 - 10003825889_D11_001_C_SAMPLE_SUZUKI_SPECIFIC_DRAWING_DC_DC_V_04_active.tif` | Mechanical/product drawing with title block, parts information, standards, and special-characteristic content |
| `10003149116_D11_001_CEPS_NSK_A3W3_HEATSINK 1` | NSK CEPS A3W3 heatsink | `data/drawings/raw/10003149116_D11_001_CEPS_NSK_A3W3_HEATSINK 1.tif` | Complex mechanical drawing with many views, standards, notes, revision/compliance information, and special characteristics |
| `33570-74Q00-000` | Customer/product drawing variant | `data/drawings/raw/33570-74Q00-000.TIF` | Mechanical/product drawing variant used in SC and title-block extraction checks |
| `IBS_Global_TATA_M6` | TATA M6 intelligent battery sensor | `data/drawings/raw/IBS_Global_TATA_M6.tif` | Mechanical/product drawing with title-block, compliance, and characteristic information |
| `15007E_ADT` | PCB top assembly drawing | `data/drawings/raw/15007E_ADT.pdf` | Vector-native PCB assembly/placement plot; top-side reference inventory |
| `15007E_ADB` | PCB bottom assembly drawing | `data/drawings/raw/15007E_ADB.pdf` | Vector-native PCB assembly/placement plot; bottom-side reference inventory and test points |
| `15007E_--_LPL` | PCB layer/plot package | `data/drawings/raw/15007E_--_LPL.pdf` | Multisheet PCB package containing copper, placement, and assembly plots |

The mechanical drawing labels are based on the repository's documented training-data review. The PCB labels are based on the verified layout extraction results in `.planning/STATE.md`.

## 2. Drawing and input types available

### Currently available

- **Raster mechanical drawings:** TIFF/TIF files.
- **Vector-native PCB PDFs:** PDF files with embedded text and coordinates.
- **Mult page PDF packages:** The `15007E_--_LPL` package contains multiple sheets.
- **Rendered previews:** PNG previews under `data/drawings/processed/previews/`.
- **Evidence crops and region scans:** Derived view snippets under `data/drawings/processed/view_snips/` and `data/drawings/processed/region_scan/`.
- **OCR text extracts:** Full-page and region text under `data/drawings/processed/ocr_text/`.
- **Structured drawing graph records:** JSON records under `memory/drawing_graph/`.
- **Project summaries:** Cross-drawing JSON rollups under `memory/project_summary/`.

### Intended supported inputs

The v1 specification targets:

- PDF drawings, including multipage documents.
- TIFF/TIF drawings.
- Vector-native pages where embedded text and coordinates can be preferred over OCR.
- OCR text and derived evidence crops.
- Mixed product folders containing parent assemblies, child parts, PCB drawings, manufacturing drawings, and inspection drawings.

### Designed for later phases

These are planned inputs, not yet fully implemented in the current POC:

- Gerber X2/X3 and Gerber Job files.
- IPC-D-356 netlists.
- BOM and centroid CSV files.
- Stack-up and impedance tables.
- Schematic/netlist data.
- ODB++ and IPC-2581 packages.
- Controlled manufacturing and inspection documents.

## 3. Work products that can be created

### A. Source and ingestion products

1. **Source inventory**
   - File name, file type, size, hash, page count, and detected drawing role.
2. **Normalized document package**
   - Canonical page images, embedded text, page metadata, and content-addressed derived artifacts.
3. **Unreadable-file quarantine report**
   - Clear failure reason and source reference for corrupt or unsupported files.
4. **Drawing-role classification**
   - Assembly, child part, PCB fabrication, PCB assembly, manufacturing, inspection, or unknown, with confidence and human override.

### B. Evidence-backed extraction products

5. **Title-block record**
   - Drawing number, title, customer/project, revision, material, scale, sheet information, and evidence location.
6. **Revision and compliance record**
   - Revision rows, dates, descriptions, approvals, compliance markers, and source crops.
7. **Parts-list/BOM record**
   - Item numbers, callouts, part numbers, quantities, descriptions, and links to child drawings.
8. **Notes and standards register**
   - ISO, JASO, GD&T, VDA, VDG, HN-series, REACH/ELV/IMDS, and other cited requirements with evidence.
9. **Special-characteristic register**
   - SC/S, SC/L, SC/F, IC/P and related markers, printed summary counts, extracted callouts, and checksum status.
10. **Datum, dimension, and tolerance register**
    - Datum systems, dimensions, tolerances, GD&T symbols, and confidence/evidence context.
11. **PCB reference inventory**
    - Component references, test points, layer/side, sheet metadata, vector evidence, and marking information.
12. **Evidence envelope for every value**
    - Source file, page, bounding box, crop path, confidence, extraction method, and verification state.

### C. Product intelligence products

13. **Product Memory Map**
    - `Product -> Assembly -> Part -> Characteristic -> Document -> Evidence` graph.
14. **BOM-to-child-drawing reconciliation**
    - Matched callouts, unmatched callouts, and orphan drawings.
15. **Cross-document validation findings**
    - BOM parity, revision consistency, standards coverage, SC propagation, PCB layer/mirror consistency, and marking checks.
16. **PCB package consistency report**
    - ADT/ADB/LPL reference parity, layer order, mirror state, package completeness, and native-vector evidence.
17. **Product context query results**
    - For example: parts carrying SC/F, documents citing VDA 19, or datum schemes on a subassembly.
18. **Revision comparison and impact report**
    - Side-by-side revision differences, changed characteristics, changed standards, and escalation where critical requirements are affected.
19. **Confidence and review queue**
    - Low-confidence values, unresolved findings, missing evidence, and items requiring human confirmation.

### D. Human review and controlled outputs

20. **Review and correction record**
    - Accepted, corrected, rejected, or flagged values with immutable, attributed correction events.
21. **Verification status report**
    - Product readiness status; `not_evaluable` remains distinct from `pass`.
22. **Excel characteristic sheet**
    - Generated only from verified values and linked evidence.
23. **Word compliance or drawing-review summary**
    - Findings, standards, revisions, open actions, and evidence references.
24. **PPTX management or engineering review pack**
    - Product overview, key findings, evidence snapshots, risks, and decisions.
25. **Audit trail and export manifest**
    - Who reviewed what, when, source hashes, configuration version, and exported records.

## 4. Evidence-first workflow

### Step 1: Define the product input set

1. Select one product folder or drawing set.
2. Preserve source files without mutation.
3. Register each source file and calculate a reproducibility hash.
4. Keep all source data local by default.

### Step 2: Ingest and classify

1. Normalize PDF and TIFF inputs.
2. Detect vector-native pages.
3. Prefer embedded text and coordinates when available.
4. Render raster evidence where required.
5. Classify each document by drawing role.
6. Quarantine unreadable files instead of silently skipping them.

### Step 3: Extract with evidence

1. Detect semantic anchors and relevant regions.
2. Use fixed regions only as an explicitly marked fallback.
3. Run OCR for raster content and preserve raw OCR text.
4. Extract title blocks, revisions, parts lists, notes, standards, SC/IC markers, datums, dimensions, and tolerances.
5. Preserve a bounding box and source crop for every extracted value.
6. Attach confidence, method, page, source path, and review state.

### Step 4: Build the product memory map

1. Create product, assembly, part, characteristic, document, and evidence nodes.
2. Match parts-list callouts to child drawing identifiers.
3. Report matched, unmatched, and orphan relationships explicitly.
4. Persist structured records and project summaries.
5. Bridge verified product context into the project memory system when that phase is implemented.

### Step 5: Validate across documents

1. Run drawing-level rules such as SC checksum and standards detection.
2. Run product-level rules such as BOM parity, revision consistency, and SC propagation.
3. Run PCB rules such as package completeness, layer order, mirror parity, marking presence, and reference parity.
4. Emit findings with severity and evidence.
5. Use `not_evaluable` when required inputs are absent; never convert it to `pass`.

### Step 6: Human review and sign-off

1. Present each value beside its source evidence.
2. Let a reviewer accept, correct, reject, or flag it.
3. Store corrections as immutable, attributed events.
4. Block verified status while failed findings or unreviewed low-confidence values remain.
5. Feed confirmed corrections back into evaluation fixtures.

### Step 7: Query and export

1. Answer product-context questions from verified records.
2. Compare revisions and escalate critical changes.
3. Generate Excel, Word, or PPTX outputs only from verified data.
4. Include source references, evidence crops, confidence, and an audit manifest.

## 5. Engineering delivery workflow

Every implementation task follows the locked GSD sequence in `.planning/v1/PLAN.md`:

1. **G1 SPEC:** Trace the task to a requirement or documented product need.
2. **G2 RED:** Add a failing, focused test or verification check.
3. **G3 GREEN:** Implement the smallest change that satisfies the check.
4. **G4 REVIEW:** Use a fresh reviewer for correctness, security, silent-failure, and evidence risks.
5. **G5 VERIFY:** Run tests, lint, type checks, build checks, and evaluation regression checks.

The current product sequence is:

1. Phase 0: make the repository clean-clone ready.
2. Phase 1: create the immutable extraction evaluation baseline.
3. Phase 2: build typed domain models and rules.
4. Phase 3: improve ingestion and evidence-backed extraction.
5. Phase 4: build the Product Memory Map.
6. Phase 5: add FastAPI, workers, review, auth, audit, and egress controls.
7. Phase 6: build the review UI and export center.
8. Later phases: controlled CAM inputs, advanced integrations, and explicitly approved optional visualization.

## 6. Non-negotiable controls

- Keep the repository and drawing data private.
- Default to zero outbound calls and local processing.
- Do not send drawings, OCR text, crops, or extracted proprietary values to public AI services.
- No extracted value is valid without provenance and evidence.
- `not_evaluable` is never a silent pass.
- Do not claim accuracy improvements before the evaluation baseline measures them.
- Do not introduce 3D/CAD/simulation into v1; those remain deferred.
