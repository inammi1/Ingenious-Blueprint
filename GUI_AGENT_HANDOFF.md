# Ingenious Blueprint — Full Project Handoff for GUI / Connector / App Architecture LLM

This document is the complete engineering context package for building the GUI, connectors, workflow, and product UX for Ingenious Blueprint.

Use this as the source of truth when generating the UI, backend contract, front-end components, review workflow, and integration glue for this project.

Important: This project is confidential and air-gapped by default. The source drawings and project data are proprietary and must not be uploaded to any public or cloud-hosted AI service.

---

## 1. Project identity

Project name: Ingenious Blueprint

Working product definition:
Ingenious Blueprint is a Product Drawing Intelligence Platform for automotive engineering data. It turns a folder of drawings for one product into a single queryable, auditable Product Memory Map with evidence-linked extraction, cross-document validation, and an industrial-grade review UI.

The system is designed to ingest parent assembly drawings, child-part drawings, PCB fabrication/assembly plots, and manufacturing/inspection drawings; extract the engineering facts; reconcile relationships across documents; and let reviewers confirm or correct the data before it becomes a verified product record.

Primary domain: automotive engineering drawing interpretation and engineering data extraction.

Primary input types: PDF, TIFF/TIF, OCR output and derived crop extracts.

Key output: a structured product memory map of parts, revisions, standards citations, special characteristics, datums, dimensions, and evidence.

---

## 2. Core problem

The core engineering challenge is that a product's truth is spread across multiple disconnected engineering artefacts. A human reviewer currently has to read multiple drawings, mentally reconcile their relations, validate counts, compare revisions, and risk missing critical characteristics.

The consequences include:
- rework
- quality escapes
- supplier non-conformance
- certification risk
- missed special characteristics or standards obligations
- production or inspection errors from misread data

The project exists to reduce these failures by turning a drawing set into one structured, reviewable, evidence-backed product model.

---

## 3. Strategic differentiators (must be preserved in design choices)

The project differentiates itself from competitors in the following ways:

1. Product-level memory map, not single-drawing extraction
   Competitors build toolchains that parse a drawing. This project builds a product graph: parent assembly → child part → PCB → manufacturing records → evidence.

2. Air-gapped and on-prem by default
   This is a core business and IP property. The default architecture must allow zero outbound network calls.

3. PCB + CAM layer support
   The project already handles PCB vector extraction and is designed to eventually support Gerber, IPC-D-356 and other CAM-related files.

4. Evidence-first, human-in-the-loop review
   Every extracted value must maintain provenance: crop, page, source file, confidence, method, and reviewer state.

5. Cross-document validation and findings engine
   The system is not just a field extractor. It performs rule checks across the full product folder and emits findings, not just raw values.

---

## 4. Current repository state and verified findings

The repository already contains a demo-grade POC and a working initial extraction pipeline.

This repository is versioned on GitHub and contains the following active project areas:
- START-HERE.md
- .planning/v1/SPEC.md
- .planning/v1/PLAN.md
- .planning/v1/DECISIONS.md
- .planning/STATE.md
- scripts/
- data/
- memory/
- exports/
- tests/

Verified status:
- The project is not yet production-ready.
- The repo had initial clean-clone issues and machine-specific hardcoded paths.
- The project has a working POC, but it is not robust yet.
- Several findings were documented as evidence, not assumptions.

Verified current findings (ground truth recorded in the repo):
- Hardcoded Tesseract path exists in the old POC: C:\Program Files\Tesseract-OCR\tesseract.exe
- Fixed fractional crop regions are used in the POC and break across different drawing templates
- OCR quality is limited by bilingual EN/DE content and lack of German Tesseract language pack in the environment
- SC checksum logic works, but actual OCR extraction misses values on some drawings, causing checksum failures
- Title-block parsing is only fully correct on some drawings; template variance causes failures
- The project is intended to support a full product tree memory map and evidence-linked review workflow, not only one drawing
- The system is intended to be air-gapped, local-first, and privacy-preserving

Important: This repository contains real proprietary supplier/OEM drawing data (Hella, Suzuki/Maruti, NSK, TATA). It must remain private.

---

## 5. Locked project decisions (explicitly not open for re-litigating)

The following decisions are locked and must be honored in the design and the GUI:

D-001: v1 scope = Product Memory Map + robust extraction + web UI. 3D/CAD/simulation deferred to v2.

D-002: Stack = FastAPI backend + Next.js + TypeScript + Tailwind + shadcn/ui frontend.

D-003: Air-gapped by default. Zero outbound network calls in the default configuration.

D-004: Higgsfield is only allowed via an opt-in VisualizationProvider adapter behind controlled policy. It is never used as engineering evidence and is never allowed in air-gapped builds by default.

D-005: Methodology = GSD (spec → plan → tasks → TDD → review → verify → remember), executed through ECC agents and skills.

D-006: Evaluation harness and immutable baseline before any extraction improvement work.

D-007: Phase 0 blocks all other work until the project runs from a clean clone.

D-008: Domain layer has zero I/O dependencies.

D-009: An extracted value without a bounding box and source crop is not a valid value.

D-010: not_evaluable is a first-class rule outcome and must never be silently treated as pass.

D-011: Current product tree data is partial; UC-02 is only validated against synthetic fixtures until real data arrives.

D-012: OCR engine choice remains open until measured on the eval baseline, but the system must support bilingual OCR and evidence retention.

D-013: The proprietary drawing data is committed to a private GitHub repo at the owner's explicit accepted risk; the repo must not be public.

---

## 6. Product scope and use cases

### v1 committed use cases

UC-01 Product ingestion
Drop a folder of mixed PDF/TIFF drawings for one product; the system classifies each as assembly / child part / PCB fab / PCB assembly / manufacturing / inspection / unknown.

UC-02 Product tree assembly
Build the product tree from parent and child drawing relationships, matching parts list callouts to child drawing files and reporting unmatched items.

UC-03 Evidence-linked extraction
For every field extracted, keep evidence: source crop, bounding box, page, confidence, extraction method, and reviewer status.

UC-04 Cross-document validation
Run rules over the product set: SC checksum, BOM parity, revision consistency, standards coverage, PCB layer/mirror/marking validation, etc.

UC-05 Human review and sign-off
Reviewer can confirm or correct extracted values. Corrections become versioned, attributed events.

UC-06 Product context query
The user asks questions like:
- which parts carry SC/F?
- which parts cite VDA 19?
- what is the datum scheme on this subassembly?

UC-07 Revision diff
Compare two revisions and highlight what changed; escalate if the change touches a special characteristic or standard requirement.

UC-08 Controlled document export
Generate Excel characteristic sheets, Word compliance summaries, or PPTX review packs only from verified data.

UC-09 Audit trail
Every value must be traceable back to its source file and crop region.

### v2 designed-for but deferred

- Parametric 3D reconstruction
- Exploded view and assembly sequence
- Vehicle fitment/packaging checks
- FEA or thermal simulation handoff
- Higgsfield marketing/visual augmentations
- Full Gerber X2/X3 CAM rule engine

---

## 7. Functional requirements

### Ingestion and normalization
REQ-001: Accept PDF and TIFF/TIF files, mult-page, up to 400 MPx per page.

REQ-002: Classify each drawing into a role with confidence and a human override.

REQ-003: Detect vector-native pages and prefer embedded text/coordinates over OCR.

REQ-004: Never mutate source files; derived artifacts go to a content-addressed store.

REQ-005: Reject or quarantine corrupt/unreadable files with a clear error instead of silent skip.

### Extraction
REQ-010: Use semantic anchors and region detection, not fixed crop ratios by default.

REQ-011: Support bilingual OCR with eng + deu and shipping the language pack in the deployment artefact.

REQ-012: Re-OCR at higher DPI when confidence falls below threshold.

REQ-013: Every field includes value, bbox, page, crop path, confidence, extraction method, and verifiable status.

REQ-014: Extract title block fields, revision history rows, parts list entries, notes, standards citations, SC and IC markers, datums, dimensions, and tolerances.

REQ-015: Extraction must be deterministic and reproducible for the same input and config version.

### Product memory map
REQ-020: Model product as typed graph: Product → Assembly → Part → Feature/Characteristic + Document + Evidence.

REQ-021: Resolve parts-list callouts to child drawing files and report matched/unmatched/orphan.

REQ-022: Persist to ECC Memory Vault and a queryable relational/graph store.

REQ-023: Support multiple revisions concurrently with diff support.

### Rules and validation
REQ-030: Rules are declarative, versioned, and independently testable. Each returns status in pass / fail / flag / not_evaluable.

REQ-031: Port and harden existing rules from POC and layout validation.

REQ-032: New cross-document rules for BOM parity, revision consistency, standards coverage, and SC propagation.

REQ-033: not_evaluable must never be misreported as pass.

### Review and sign-off
REQ-040: Every field is human-correctable and correction events are immutable and versioned.

REQ-041: A product cannot reach verified status while fail findings or unreviewed low-confidence fields remain open.

REQ-042: Corrections become eval fixtures.

### Export
REQ-050: Export Excel, Word, and PPTX based only on verified data.

REQ-051: Exports are watermarked and generated only from verified records.

### API and UI
REQ-060: FastAPI backend with OpenAPI docs and async workers.

REQ-061: Next.js + TypeScript + Tailwind + shadcn UI.

REQ-062: Deep-zoom drawing viewer with extraction overlays. Clicking a field should navigate to region source evidence.

REQ-063: Interactive product-tree graph canvas.

REQ-064: Side-by-side revision diff view.

REQ-065: Findings dashboard with severity, filters, and bulk triage.

REQ-066: Full keyboard navigation and WCAG 2.1 AA review flow.

---

## 8. Non-functional requirements

NFR-01: Air-gapped by default. No outbound calls in default configuration.

NFR-02: Evidence integrity; all source crops and OCR text remain retained.

NFR-03: Determinism; same inputs and config version must produce identical extraction outputs.

NFR-04: Performance; 7-document product set must complete extraction within 10 minutes on an 8-core workstation.

NFR-05: Security; no secrets in source, access control, audit log, encryption at rest where applicable.

NFR-06: Portability; runs on Windows dev and Linux deploy without machine-specific absolute paths.

NFR-07: Observability; structured logging, timing, extraction confidence telemetry.

---

## 9. Product architecture (planned, not yet fully implemented)

Target architecture:

apps/
  api/                    FastAPI HTTP adapter
  web/                    Next.js TS frontend
  worker/                 background OCR/render/extract jobs

packages/
  blueprint-core/
    settings, logging, errors, content-addressed store
  blueprint-domain/
    Product, Assembly, Part, Characteristic, Document, Evidence, Finding
    rules engine with zero I/O dependencies
  blueprint-ingest/
    PDF/TIFF normalization, page render, vector detection
  blueprint-extract/
    anchor detection, OCR pipeline, field parsers
  blueprint-pcb/
    vector PCB extraction logic
  blueprint-memory/
    persistence + ECC Memory Vault bridge
  blueprint-export/
    xlsx/docx/pptx generation
  blueprint-viz/
    visualization provider layer

Core architectural rules:
- Domain purity: domain layer imports nothing but stdlib + pydantic; no OCR, HTTP, or renderer dependencies.
- Evidence is structural; a value is invalid without bbox and source crop.
- Every field carries confidence and extraction methodology.
- Egress is an explicit capability controlled by EgressPolicy.
- No absolute paths; Tesseract, Poppler, and data roots resolve via settings + auto-discovery.

---

## 10. Data contracts and domain objects

The product should be represented in a typed graph and in a structured evidence model.

Likely entity domains:
- Product
- Assembly
- Part
- Characteristic
- StandardReference
- Revision
- Document
- Evidence
- Finding
- UserReview
- CorrectionEvent

Each extracted field should likely carry:
- value
- field_name
- page_number
- source_document_id
- source_crop_path
- bbox coordinates
- confidence
- extraction_method
- reviewer_id
- verification_status
- review_event_history

Findings should likely carry:
- rule_id
- status
- severity
- evidence references
- notes
- implicated part or document

---

## 11. Review workflow UX requirements

The GUI should support the following workflow:

1. Upload or ingest a product folder
2. Show product tree and document list
3. Review extracted values with evidence crops
4. Flag low-confidence or incorrect values
5. Correct mismatches and attach reason
6. Run validation rules across documents
7. Inspect rule results with evidence and severity
8. Verify or reject the product before export

The UX is industrial, dense, and calm. It is designed for long-cycle engineering review rather than flashy SaaS browsing.

The interface must emphasize trust and evidence, not decorative UI.

Recommended interface features:
- deep-zoom drawing canvas
- overlay of extracted value regions
- side-by-side revision diff
- product tree graph
- findings dashboard
- keyboard-first review workflow
- confidence coloring
- traceable evidence pinning

Keyboard-first required actions conceptually:
- J / K to navigate fields
- A accept
- C correct
- F flag

This is not just aesthetic. The system is designed for hours-long engineering review sessions.

---

## 12. GUI / product page blueprint

Here is the expected front-end composition.

### Page 1: Product Ingestion and Overview
- upload product folder
- show product name and document count
- show ingestion status
- show classification summary by drawing role
- show warnings and quarantine items

### Page 2: Product Tree / Assembly Explorer
- product graph overview
- drawings segmented by role
- parent-child connections
- unmatched items list
- part and assembly relationship table

### Page 3: Drawing Review Canvas
- deep-zoom viewer
- extracted field overlays on source drawing
- evidence crop side panel
- metadata and confidence bars
- quick actions: accept / correct / flag / comment

### Page 4: Findings Dashboard
- all validation findings with severity
- filters by rule, document, part, status
- ability to bulk triage
- ability to export findings summary

### Page 5: Revision Diff View
- compare old and new revisions
- highlight fields changed
- escalate if special characteristics or standards change
- show review state and evidence

### Page 6: Export Center
- verify state gated before export
- export Excel / Word / PPTX
- watermarking and product metadata

---

## 13. Data sources and file structure relevant to the app

### Key repository areas

START-HERE.md
Project onboarding and constraints.

.planning/v1/SPEC.md
All functional and non-functional requirements.

.planning/v1/PLAN.md
Phases, tasks, dependency order, gate sequence, architecture layout.

.planning/v1/DECISIONS.md
All locked decisions.

.planning/STATE.md
Current verified status and known limitations.

scripts/
- poc_extract.py: original OCR pipeline
- enhance_poc_extract.py: SC checksum and logic improvements
- extract_layout_drawings.py: PCB vector extraction pipeline
- parse_cam_data.py: CAM parser stubs for future work
- create_management_pitch_deck.py: deck generation
- record_poc_execution.py and other support scripts

memory/
- drawing_graph/*.json: per-drawing extracted record JSON
- project_summary/*.json: aggregated claims and rollups

data/
- drawings/raw/: proprietary source drawings
- drawings/processed/: OCR text and cropped evidence
- training data/: PCB layout and training sample archive

tests/
- test_extract_layout_drawings.py
- test_enhance_poc_extract.py
- current regression tests for the working logic

---

## 14. Existing POC and extracted outputs that the GUI should understand

The system already produces outputs like:
- OCR text files per region
- view snips by drawing
- project summary JSON
- drawing graph JSON per document
- cross-drawing rollup summaries

Example output classes in the memory files include:
- drawing_id
- title_block metadata
- revision_compliance_raw_text
- parts_list_raw_text
- standards_and_certifications_detected
- special_characteristics
- region_boxes_pixels
- view_snips

These outputs should become displayed entities in the GUI review UI.

---

## 15. OCR and extraction constraints

The project currently relies on OCR-based extraction and must support the following considerations:
- Bilingual text with English and German content
- Different drawing templates across customer variants
- Full-page OCR for standards and SC summary scan
- Evidence crops and region bounding boxes
- Use of Tesseract, with config and language handling
- Validation logic that checks printed SC counts against actual callouts

Important technical risk: the old code uses hardcoded Tesseract path, and the repo must move toward environment-based configuration to allow a clean clone to run.

---

## 16. Air-gap / Egress policy

This is one of the most important architectural requirements.

Default rule:
- No outbound network access
- No cloud-hosted AI calls by default
- Egress must be an explicit capability, not a default

Allowed exceptions:
- only if a project-level EgressPolicy explicitly permits it
- only for approved, non-proprietary assets
- only after human review and logging

Never allowed by default:
- sending drawing files to public LLM APIs
- uploading proprietary OEM drawings to hosted services
- using public APIs as a hidden default runtime dependency

This is critical to the product story, legal context, and engineering integrity.

---

## 17. Higgsfield decision for UI / visual layer

The project can optionally support a Higgsfield adapter for approved concept rendering, but only under a controlled port architecture.

Allowed usage:
- sanitized non-IP assets only
- marketing / concept visuals only
- human approval required per-render
- logged and auditable
- separate from engineering evidence and product memory data

Not allowed:
- using Higgsfield outputs as engineering truth
- piping real drawing data through an external render service
- merging those outputs into the verified product record

This should be modeled as a VisualizationProvider port with LocalRenderer and HiggsfieldRenderer implementations.

---

## 18. Development methodology to use while building the app

The project is built under GSD methodology with ECC.

Required workflow:
1. Spec references
2. failing test first
3. smallest implementation that passes
4. fresh-context review
5. verification gate with lint, types, tests, and eval baseline

This means the UI and connectors should be built with test-first discipline, not ad hoc prototyping.

---

## 19. Entrypoint requirement for the next LLM

When another LLM is asked to build the GUI or connectors, it should do the following in order:

1. Read START-HERE.md and the locked project docs
2. Treat the repo as private and air-gapped by default
3. Respect D-003, D-004, D-006, D-009, D-010
4. Build the front end around evidence-first review and product memory graph
5. Build connectors around FastAPI backend, OCR extraction, validation, and product memory store
6. Keep the UI and app architecture aligned with the product-level memory model, not a single document viewer
7. Avoid any default cloud AI integration or outbound egress
8. Favor auditability and technical trust over flashy UI

---

## 20. Recommended app architecture decisions for GUI implementers

The GUI should be built as a review and workbench tool, not a generic file manager.

Recommended approach:
- App shell: dark engineering console UI
- Main workflow: product ingestion → validation → evidence review → sign-off → export
- Main data panel: product tree graph and document relationships
- Main canvas: deep zoom drawing viewer with overlays
- Secondary panel: evidence crop, confidence, and metadata
- Tertiary panel: findings dashboard and rule checks
- Action bar: accept / reject / flag / correction / comment

The primary user story is: “I need to trust the data and trace it back to the drawing and the rule that generated it.”

---

## 21. What the GUI must absolutely include

The front-end must support:
- drawing upload and classification
- product tree graph
- evidence-linked field inspection
- revision comparison
- rule findings and severity classification
- human reviewer actions with audit history
- export pack generation from verified data only
- keyboard navigation for review-heavy workflows
- confidence visuals
- local-first/offline default operation

The GUI should not be a generic dashboard. It is a manufacturing review and product intelligence interface.

---

## 22. What the connectors must provide

The backend connectors and app integration should support these categories:

A. Ingestion connectors
- folders of PDF/TIFF/TIF drawings
- classification of input files
- quarantine on unreadable files

B. Extraction connectors
- OCR engine / region parser interface
- vector detection and page render interface
- evidence crop generation
- confidence scoring output

C. Validation connectors
- SC checksum validation
- BOM parity check
- standards detection and comparison
- revision-change detection
- rule result evaluation

D. Query connectors
- product tree queries
- drawing and part retrieval
- evidence lookup by field name or part id
- revision diff queries

E. Review connectors
- reviewer corrections
- audit trail recording
- verification state transitions

F. Export connectors
- Excel export
- Word export
- PPTX export

---

## 23. Current execution status summary

The project is currently in the early setup and Phase 0 baseline stage. The critical blockers already identified are:
- clean-clone portability issues
- hardcoded paths
- missing environment contract
- no eval harness baseline yet
- no full package structure yet
- no proper layered architecture reflected in code

The plan is to complete Phase 0, then Phase 1, then extraction improvements, then product memory model, then UI and API work.

---

## 24. Final instruction to the next LLM

Build the GUI and connectors for a local-first engineering document intelligence application that is built around evidence, product traceability, and reviewability — not around generic file processing.

Respect all constraints in this document and in the locked project documents.

Do not assume cloud AI access is available.
Do not optimize for flashy UI at the cost of auditability.
Do not treat low-confidence or unverified data as valid.
Do not allow the product to operate without evidence provenance and reviewer sign-off.

The app must feel like an engineering review console for a manufacturing-quality product memory map.

---

## 25. Short version for direct reuse by another AI agent

If you need the plain-language version to paste into another model, use this:

"Build the GUI and connector architecture for Ingenious Blueprint, a local-first automotive product drawing intelligence platform. It ingests engineering drawings for one product, classifies them, extracts values with evidence provenance, validates them across the product tree, and lets reviewers confirm or correct data before export. The app must be air-gapped by default, support product-level memory mapping, support deep-zoom review, evidence overlays, revision diff, findings dashboard, and export-generation from verified data only. Use Next.js / TypeScript / Tailwind / shadcn UI and a FastAPI backend. The data model is product → assembly → part → characteristic → document → evidence. Every extracted field must carry confidence, bbox, crop path, page, reviewer status, and audit trail. Build for industrial-quality review workflow, not generic SaaS UI. Respect the confidential, private nature of the repo and never assume outbound network or cloud AI calls are available."

---

This document is intentionally comprehensive so another LLM can build the GUI and connector architecture accurately while staying inside the repo’s locked decisions and product intent.
