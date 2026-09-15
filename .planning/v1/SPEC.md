# SPEC — Ingenious Blueprint v1

**Product name (working):** Ingenious Blueprint — Product Drawing Intelligence Platform
**Spec status:** DRAFT — pending sign-off
**Methodology:** GSD (spec → plan → tasks → TDD → review → verify) executed through ECC agents/skills
**Owner decision log:** see `DECISIONS.md`

---

## 1. Problem Statement

A Tier-1 automotive supplier holds a product's engineering truth scattered across
disconnected artefacts: a parent assembly drawing, N child-part drawings, PCB
fabrication/assembly plots, and manufacturing/inspection drawings. Today a human
must read all of them, hold the relationships in their head, and manually
reconcile them. Misreading a dimension, a datum, or a Special Characteristic
(SC/F, SC/L, SC/S, IC/P) causes rework, quality escapes, supplier non-conformance
and certification risk.

**v1 solves:** turn a folder of drawings for ONE product into a single, queryable,
auditable **Product Memory Map** with evidence-linked extraction and
cross-document validation, reviewable through an industrial-grade web UI.

---

## 2. Market Validation (verified 2026-09-15)

Confirmed live commercial products in this space:

| Vendor | What they do | Gap we exploit |
|---|---|---|
| **qualityengineer.ai** (Blueprint Intelligence) | Extracts callouts, **SC/CC characteristics**, material specs, standards → feeds APQP | Single drawing; cloud; no product tree; no PCB |
| **Werk24** | PMI/GD&T/tolerances/threads → JSON for RFQ automation | RFQ-focused; cloud API; no compliance/audit trail |
| **Glypad** Drawing Intelligence | BOM, title blocks, GD&T, vector layers | Cloud; no cross-document reconciliation |
| **AxioExtract** | Notes, revision history, dimensional callouts, GD&T frames | Extraction only; no rules engine |
| **DrawingHub** | Numbers/titles/revisions (mining, electrical, civil) | Not automotive-specific |
| **Draft AI** | Standards compliance + cost estimates "in seconds, no manual review" | "No manual review" is a liability in IATF 16949 contexts |
| **Apryse** | CAD title block extraction SDK | Component, not a product |
| **CoLab** | GD&T tooling / drawing checkers | Review collaboration, not extraction |

**Conclusion:** the market is real and funded, but **fragmented at the single-drawing level**.

### 2.1 Differentiators (our moat — must be preserved in every design decision)

1. **D1 — Product-level memory map.** Competitors extract *a drawing*. We build *a product*: parent ↔ child ↔ PCB ↔ manufacturing, cross-reconciled.
2. **D2 — Air-gapped / on-prem.** Every competitor is cloud SaaS. OEM/Tier-1 IP (Hella, Suzuki, NSK, TATA) frequently cannot leave the network. This alone wins deals.
3. **D3 — PCB + CAM layer.** No mechanical-drawing vendor parses Gerber/IPC-D-356. We already have working vector PCB extraction.
4. **D4 — Evidence-first, human-in-the-loop.** Every extracted value carries a crop, a source coordinate, an OCR confidence, and a reviewer sign-off. Built for IATF 16949 auditability, explicitly rejecting "no manual review".
5. **D5 — Cross-document validation rules.** SC checksum, BOM↔child-drawing parity, PCB↔enclosure mounting parity. Findings, not just fields.

---

## 3. Users & Jobs To Be Done

| Persona | Job to be done |
|---|---|
| Design engineer | "Show me every dimension, datum and SC across this whole product without re-reading 7 drawings." |
| Quality engineer | "Prove the SC/F and SC/L counts match the printed summary, and give me the evidence crop." |
| APQP / PPAP preparer | "Generate the ballooned characteristic list and inspection sheet from the drawing set." |
| Supplier quality | "This supplier sent rev C — what changed vs rev B, and does any change touch an SC?" |
| Document control | "Find every part in our archive that cites HN 22025 or ISO 14405." |

---

## 4. Use Cases (v1 = MUST, v2 = 3D/simulation track)

### v1 — Committed

- **UC-01 Product ingestion.** Drop a folder of mixed PDF/TIFF drawings for one product; system classifies each as assembly / child part / PCB fab / PCB assembly / manufacturing / inspection.
- **UC-02 Product tree assembly.** Parse the parent parts list, match callouts to the child drawing files, build the BOM hierarchy. Report unmatched items on both sides.
- **UC-03 Evidence-linked extraction.** Title block, revision table, parts list, notes, standards, SC/IC markers, datums, dimensions — each with a source crop + bbox + confidence.
- **UC-04 Cross-document validation.** Run the rules engine (SC checksum, BOM parity, revision consistency, standards coverage, PCB layer/mirror/marking rules) and emit pass / fail / flag / not-evaluable findings with quantitative evidence.
- **UC-05 Human review & sign-off.** Reviewer confirms or corrects any field in the UI; corrections are versioned, attributed, and fed back as training/eval data. Nothing is "verified" without a human.
- **UC-06 Product context query.** Ask the memory map: "which parts carry SC/F?", "every part citing VDA 19", "what is the datum scheme on the heatsink?".
- **UC-07 Revision diff.** Compare two revisions of the same product; highlight what changed, escalate if a change touches an SC or a statutory standard.
- **UC-08 Controlled document export.** Generate Excel characteristic/inspection sheets, Word compliance summaries, and a PPTX review pack from verified data only.
- **UC-09 Audit trail.** Every value traceable: file → page → region → crop → OCR pass → rule → reviewer → export.

### v2 — Designed-for, not built in v1

- UC-10 Parametric 3D reconstruction (CadQuery/OpenCASCADE → STEP).
- UC-11 Exploded view & assembly sequence.
- UC-12 Vehicle fitment / packaging envelope check.
- UC-13 FEA / thermal / vibration simulation handoff.
- UC-14 Cinematic renders & concept visualisation (Higgsfield adapter).
- UC-15 Full Gerber X2/X3 + IPC-D-356 CAM rule engine (spec already exists).

---

## 5. Functional Requirements

### Ingestion & Normalisation
- **REQ-001** Accept PDF (vector and raster) and TIFF/TIF, multi-page, up to 400 MPx per page.
- **REQ-002** Classify each file into a drawing role (assembly / child / pcb_fab / pcb_assembly / manufacturing / inspection / unknown) with a confidence and a human override.
- **REQ-003** Detect vector-native pages and use embedded text/coordinates in preference to OCR.
- **REQ-004** Never mutate source files; all derived artefacts written to a content-addressed store.
- **REQ-005** Reject or quarantine corrupt/unreadable files with an actionable error, never a silent skip.

### Extraction
- **REQ-010** Locate regions by **semantic anchors** (keyword landmarks + ruling-line detection), not fixed fractional crops. Fallback to fixed crop only when anchors fail, and mark the result `low_confidence`.
- **REQ-011** Bilingual OCR (`eng` + `deu`) with the language pack shipped in the deployment artefact.
- **REQ-012** Multi-DPI escalation: re-OCR a region at higher DPI when confidence is below threshold.
- **REQ-013** Every extracted field carries: value, bbox, page, source crop path, OCR confidence, extraction method, and `verified_by` (null until human sign-off).
- **REQ-014** Extract: title block fields, revision history rows, parts list rows, notes, standards citations, SC/IC markers, datum identifiers, dimensional callouts with tolerances.
- **REQ-015** Extraction must be deterministic and reproducible for a given input + config version.

### Product Memory Map
- **REQ-020** Model the product as a typed graph: `Product → Assembly → Part → Feature/Characteristic`, plus `Document` nodes and `EVIDENCES` edges.
- **REQ-021** Resolve parts-list callouts to child drawing files; report `matched`, `unmatched_callout`, `orphan_drawing`.
- **REQ-022** Persist to the ECC Memory Vault (`ecc.memory.v1`) **and** a queryable relational/graph store. Vault is the portable context layer; the store is the query surface.
- **REQ-023** Support multiple revisions of the same product concurrently, with a diff API.

### Rules & Validation
- **REQ-030** Rules are declarative, versioned, and independently testable; each returns `{rule_id, status ∈ {pass, fail, flag, not_evaluable}, evidence, details}`.
- **REQ-031** Port and harden existing rules: `PROD-SC-001` (SC checksum), `LAY-PKG-001`, `LAY-LAYER-001`, `LAY-MIRROR-001`, `LAY-XDOC-001`, `LAY-MARK-001`, `LAY-META-001`, `LAY-DATA-001`, `LAY-STD-001`.
- **REQ-032** New cross-document rules: `PROD-BOM-001` (parts list ↔ child drawing parity), `PROD-REV-001` (revision consistency across the set), `PROD-STD-001` (standards coverage), `PROD-SC-002` (SC propagation parent→child).
- **REQ-033** `not_evaluable` is a first-class outcome and must never be silently reported as `pass`.

### Review & Sign-off
- **REQ-040** Every field is human-correctable; corrections are immutable, versioned events with actor + timestamp + reason.
- **REQ-041** A product cannot reach `verified` state while any `fail` finding or unreviewed `low_confidence` field remains open.
- **REQ-042** Corrections are exported as ground-truth fixtures for the eval harness.

### Export
- **REQ-050** Export Excel characteristic/inspection sheet, Word compliance report, PPTX review pack.
- **REQ-051** Exports are generated **only** from verified data and are watermarked with product, revision, and verification state.

### API & UI
- **REQ-060** FastAPI backend, OpenAPI-documented, async, with background job workers for rendering/OCR.
- **REQ-061** Next.js + TypeScript + Tailwind + shadcn/ui frontend.
- **REQ-062** Deep-zoom drawing viewer with extraction overlays; clicking a field pans/zooms to its source region.
- **REQ-063** Interactive product-tree graph canvas.
- **REQ-064** Side-by-side revision diff view.
- **REQ-065** Findings dashboard with severity, filter, and bulk triage.
- **REQ-066** Full keyboard navigation and WCAG 2.1 AA for the review workflow (reviewers use this for hours).

---

## 6. Non-Functional Requirements

- **NFR-01 Air-gapped by default.** Zero outbound network calls in the default configuration. Egress is a build-time and runtime capability that must be explicitly enabled.
- **NFR-02 Evidence integrity.** Source crops and OCR text are retained for the life of the record.
- **NFR-03 Determinism.** Same input + same config version ⇒ byte-identical extraction output.
- **NFR-04 Performance.** A 7-document product set completes extraction within 10 minutes on a 8-core workstation; UI interactions < 200 ms p95 excluding job execution.
- **NFR-05 Security.** No secrets in source; uploaded drawings encrypted at rest; per-project access control; full audit log.
- **NFR-06 Portability.** Runs on Windows workstation (dev) and Linux container (deploy). No machine-specific absolute paths anywhere.
- **NFR-07 Observability.** Structured logging, job status, per-stage timing, extraction confidence telemetry.

---

## 7. Higgsfield — Scoped Decision

**Conflict:** NFR-01 (air-gapped) vs. the request to use Higgsfield (cloud SaaS).

**Resolution — Visualization Provider port:**

- A `VisualizationProvider` interface with two adapters: `LocalRenderer` (default; Blender/PyVista, offline) and `HiggsfieldRenderer` (opt-in).
- `HiggsfieldRenderer` is **disabled by default** and unavailable in air-gapped builds.
- It may only receive **sanitised, non-IP assets**: no part numbers, no dimensions, no customer names, no title blocks, no drawing text.
- Every outbound call requires explicit per-render human approval, is logged, and is rate-limited.
- Higgsfield output is **marketing/concept only**. It is never engineering evidence, never enters the memory map as fact, and is watermarked as AI-generated.

**Rationale:** Higgsfield is a generative video/image platform. It produces pixels, not B-Rep solids; it cannot hold dimensional accuracy and cannot feed FEA. It is genuinely excellent for exploded-view motion, concept styling, and executive pitch reels — which is exactly and only what we will use it for (UC-14).

---

## 8. Out of Scope for v1

- Native 3D CAD reconstruction (v2, UC-10..13)
- Full Gerber/CAM rule engine (v2, UC-15 — spec retained)
- Autonomous certification sign-off (permanently out of scope)
- Generic non-engineering document processing
- Multi-tenant cloud SaaS

---

## 9. Open Items Requiring Input

- **OI-1** Complete drawing set (parent + children + PCB + manufacturing) for ONE product — user indicated *partially available*. Until supplied, UC-02 is validated against synthetic fixtures only.
- **OI-2** Target deployment host spec (OS, cores, RAM, GPU availability).
- **OI-3** Controlled document templates (Word/Excel/PPTX) in their official corporate format.
- **OI-4** Authoritative SC/CC definition document for the customer(s) in scope.
- **OI-5** Whether an internal package registry / offline wheelhouse exists for air-gapped dependency installation.

---

## 10. Success Criteria (measurable, enforced by the eval harness)

| Metric | Baseline (current POC) | v1 target |
|---|---|---|
| Title-block field accuracy | 1/4 drawings fully correct | ≥ 95% field-level on the eval set |
| SC checksum pass rate | 0/3 evaluable passing | ≥ 90%, with 100% of failures explained by evidence |
| Standards citation recall | qualitatively good, unmeasured | ≥ 95% recall, ≥ 90% precision |
| BOM ↔ child drawing match | not implemented | ≥ 90% auto-matched, 100% of misses reported |
| Reproducibility | unknown | 100% byte-identical re-runs |
| Repo runnable from clean clone | ✗ fails | ✓ one command |
