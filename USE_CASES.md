# Ingenious Blueprint Use Cases

**Source:** `.planning/v1/SPEC.md` and `.planning/v1/PLAN.md`  
**Status:** v1 committed scope plus v2 designed-for scope  
**Date:** 2026-09-18

## v1 committed use cases

These use cases are mandatory for the v1 Product Drawing Intelligence Platform.

### UC-01: Product ingestion

Drop a folder of mixed PDF/TIFF drawings for one product. The system classifies each document as:

- Assembly
- Child part
- PCB fabrication
- PCB assembly
- Manufacturing
- Inspection
- Unknown

### UC-02: Product tree assembly

Parse the parent parts list, match callouts to child drawing files, and build the BOM hierarchy. Report unmatched items on both sides, including unmatched callouts and orphan drawings.

**Current limitation:** The complete parent-plus-child product set is only partially available. UC-02 is currently validated against synthetic fixtures until complete real data is supplied.

### UC-03: Evidence-linked extraction

Extract engineering information while retaining source evidence for every field, including:

- Title block fields
- Revision table rows
- Parts-list rows
- Notes
- Standards citations
- Special-characteristic and inspection-characteristic markers
- Datums
- Dimensions and tolerances

Every extracted value must retain a source crop, bounding box, page, confidence, extraction method, and reviewer status.

### UC-04: Cross-document validation

Run the rules engine across the product drawing set and emit findings with quantitative evidence. Validation includes:

- Special-characteristic checksum
- BOM-to-child-drawing parity
- Revision consistency
- Standards coverage
- PCB layer validation
- PCB mirror-state validation
- PCB marking validation

Every rule result uses one of these statuses:

- `pass`
- `fail`
- `flag`
- `not_evaluable`

`not_evaluable` must never be silently reported as `pass`.

### UC-05: Human review and sign-off

Allow a reviewer to confirm or correct any extracted field in the review UI. Corrections must be:

- Versioned
- Attributed to the reviewer
- Retained as immutable correction events
- Fed back as training or evaluation data

Nothing becomes verified without human review.

### UC-06: Product context query

Allow users to query the Product Memory Map with questions such as:

- Which parts carry `SC/F`?
- Which parts cite `VDA 19`?
- What is the datum scheme on the heatsink?

Queries must use the structured, evidence-linked product context rather than unsupported free-text claims.

### UC-07: Revision diff

Compare two revisions of the same product, highlight what changed, and escalate changes that affect:

- A special characteristic
- A statutory or compliance standard
- Other controlled engineering requirements

### UC-08: Controlled document export

Generate controlled engineering outputs from verified data only:

- Excel characteristic or inspection sheets
- Word compliance summaries
- PowerPoint review packs

Exports must include the applicable product, revision, verification, evidence, and audit context.

### UC-09: Audit trail

Make every value traceable through the full processing chain:

`source file -> page -> region -> crop -> OCR pass -> rule -> reviewer -> export`

The audit trail must support evidence review, correction history, reproducibility, and controlled export.

## v2 designed-for, not built in v1

These use cases are retained for future phases and are explicitly outside the v1 implementation scope.

### UC-10: Parametric 3D reconstruction

Generate parametric 3D models from drawing information, using a future CadQuery/OpenCASCADE to STEP workflow.

### UC-11: Exploded view and assembly sequence

Create exploded product views and represent assembly sequence information.

### UC-12: Vehicle fitment and packaging envelope check

Evaluate product fitment and packaging constraints within a vehicle or installation envelope.

### UC-13: FEA, thermal, and vibration simulation handoff

Prepare drawing-derived data for finite-element, thermal, or vibration simulation workflows.

### UC-14: Cinematic renders and concept visualisation

Create marketing or concept visualisations through the controlled Higgsfield adapter. This output is not engineering evidence and is not part of the air-gapped default workflow.

### UC-15: Full Gerber X2/X3 and IPC-D-356 CAM rule engine

Add full CAM parsing and validation for Gerber X2/X3 and IPC-D-356 data. The CAM specification exists, but this capability is deferred to v2.

## Scope controls

- v1 is centered on the Product Memory Map, robust extraction, cross-document validation, human review, auditability, and controlled exports.
- 3D reconstruction, simulation, cinematic visualisation, and the full CAM rule engine remain deferred.
- The project is air-gapped and local-first by default.
- Proprietary drawings, OCR text, crops, and extracted engineering values must not be sent to public or cloud AI services by default.
- An extracted value without provenance and evidence is not valid.
