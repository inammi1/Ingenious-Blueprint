# Domain Research: Automotive Drawing Intelligence

## Domain Overview
The target system sits at the intersection of industrial document intelligence, automotive engineering standards, and engineering knowledge management. The core challenge is not just recognizing text but interpreting a technical drawing the way a mechanical design engineer would.

## Key Engineering Concepts
### 1. Drawing Interpretation
A technical drawing contains:
- title block and revision history
- part number, drawing number, revision, issue date
- material and finish specification
- dimensions and tolerances
- view annotations and section cuts
- datum references
- notes and special instructions
- customer / supplier / plant identifiers

### 2. Standards and Conventions
Typical engineering standards coverage:
- ISO drawing conventions
- ISO GPS / GD&T semantics
- JASO automotive practice in relevant supplier contexts
- customer-specific design and manufacturing requirements
- process capability and control plan references

### 3. Critical Characteristics
Important design or quality features include:
- critical dimensions
- functional critical dimensions
- legal / safety critical dimensions
- special characteristics (SC/F and SC/L)
- tolerance stack-up sensitivity
- features tied to load-bearing or safety function

### 4. Datums and Reference Systems
A drawing should be interpreted in terms of:
- datum planes and axes
- primary / secondary / tertiary datum sequence
- feature control frames and associated datum references
- relationship of tolerances to datums
- assembly and manufacturing implications

## Technical Approach
A realistic implementation should combine several capabilities:
- document preprocessing and image enhancement
- OCR for technical text and tables
- view segmentation and crop detection
- symbol recognition for dimension and GD&T features
- metadata and note extraction into structured records
- rule-based engineering validation
- memory graph for drawing entities and relationships

## AI/ML Stack Direction
Recommended architecture:
- PDF/TIFF ingestion layer
- OCR engine (OCR / layout analysis)
- computer vision and geometric segmentation
- structured extraction service for dimensions/tables/notes
- engineering rules engine for critical dimension checks
- vector memory graph and summarization engine
- document template generation for Word/Excel/PowerPoint

## Compliance and Quality Considerations
- Customer and supplier drawings often contain proprietary or confidential information.
- Standard compliance and drawing interpretation are not fully deterministic; confidence scoring and human review are required.
- A traceable source mapping from extracted claim to image region is essential.

## Recommended Implementation Strategy
Use an iterative MVP approach:
1. Build reliable ingestion and OCR for a narrow drawing class.
2. Extract title block, dimensions, notes, and tables.
3. Add view segmentation and critical feature detection.
4. Add datum interpretation and special characteristic logic.
5. Add memory graph and template output workflows.
6. Validate with a human-in-the-loop quality gate.

## Summary
The project should be framed as a manufacturing document intelligence system with engineering semantics, not generic OCR. The product must understand drawing intent, standard conventions, and quality-critical manufacturing data, and it must retain that context in a structured memory model.

## Grounded Findings from Real Sample Drawings
Four real Tier-1 supplier drawings (Hella GmbH & Co. KGaA) were reviewed directly to validate the schema:
1. Suzuki/Maruti-specific DC-DC converter drawing
2. NSK CEPS A3W3 heatsink drawing (highly complex, ~40 section/detail views)
3. Near-duplicate DC-DC converter variant (customer revision)
4. TATA M6 intelligent battery sensor (quotation drawing)

Confirmed real-world structure (see `.planning/research/DRAWING-SCHEMA.json` for the full field-level schema derived from these):

- **Title block fields**: Ordering No./Material No., Document No., Revision, Scale, Format (A0/A2), Projection method, Responsible name, Department, Release date, Weight, Page/Blatt, System-ID, PEP-Phase, Status, "Replaces" reference, bilingual title (English + German "Benennung").
- **Revision history table**: index, change description, ECO number, date, department — tracked per drawing.
- **Material table** ("Werkstofftabelle"): part number, part name, and material spec per component (bilingual).
- **Datum system**: named datum features (A, B, C ... plus supplementary U1/U2, V1/V2, W1-W3, Y1/Y2, Z1-Z4) and measuring planes (MP2-MP21), with an explicit "Datum System" isometric diagram on complex drawings.
- **Special characteristics classification actually used**: SC/S (safety), SC/L (legal/regulatory), SC/F (functional), IC/P (inspection characteristic - process). Drawings include an explicit **summary count table** ("Total number of Special Characteristics and Inspection Characteristics") — e.g. one drawing listed SC/S=1, SC/L=2, SC/F=46, IC/P=10.
- **Standards actually cited on real drawings**:
  - ISO 8015 (tolerancing principle, "AD")
  - ISO 14405 (size tolerancing, "GG")
  - ISO 11469 (material marking)
  - ISO 8062 (casting/molded part tolerances)
  - Hella internal norms: HN20025/HN22025 (tolerancing issue), HN20052 (DMC marking spec), HN20037 (special characteristics), HN20100-02 (environmental standard), HN20302 (cleanliness/particle count), HN2007-20 wall thickness/porosity refs
  - VDG-P202 (mold/tool design spec, porosity/blowhole limits)
  - VDA 19 (technical cleanliness)
  - ELV 2005/EC (forbidden substances), REACH, IMDS (International Material Data System), ISIR
  - NSK Green Procurement Standard (customer-specific)
- **DMC (Data Matrix Code) marking spec**: explicit symbol size, data region, field size, module size, and content field breakdown (material number, revision status, Hella material number, sequential number, production date, manufacturer code) — this is a recurring, extractable structured block.
- **Connector/electrical data** (on sensor-type parts): mating connector part numbers (e.g. Tyco), coding scheme, and a pin assignment table (pin number to function, e.g. LIN, B+).
- **Manufacturing/process notes** are extensive free text blocks: surface treatment, burr/crack prohibitions per surface, packaging agreements, environmental/material declaration requirements, cleanliness requirements with class/particle-size/quantity tables.
- **View types actually used**: front view, rear view, isometric view, section view (A-A, B-B ... with 2-letter to 4-letter labels for repeated cuts), section cut, detail view (scaled 2:1 to 4:1), auxiliary view (with rotation angle noted).

### Implication for extraction design
- The spec/notes text is dense bilingual (German/English) free text — the extraction pipeline must handle bilingual OCR and technical abbreviations (e.g. "IC/P", "SC/F", "MP17").
- Special characteristic counts are a natural validation checksum: extracted flagged items should reconcile against the drawing's own printed summary table.
- Standards references are drawing-native (printed in notes), so standards extraction is largely NER/pattern-matching against known code formats (ISO NNNNN, HN NNNNN, VDG-PNNN, VDA NN) rather than inference.
- Datum callouts use alphanumeric labels beyond single letters (U1, W3, Z4), so datum parsing must support multi-character datum identifiers, not just single letters A-Z.
