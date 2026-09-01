# PCB Layout Drawing Research for Training

## Scope and evidence policy

The three new files are printed circuit board (PCB) layout exports, not plant, facility, packaging, or vehicle installation layouts. They require a separate information model from dimensioned product drawings.

This document uses three evidence levels:

- **Observed**: explicitly present in the supplied PDFs and traceable to a page/token/region.
- **Inferred**: derived from a stable filename or page-label convention and stored with the inference basis.
- **Applicable**: an industry standard or engineering rule relevant to this drawing class, but not claimed as a requirement unless the drawing, contract, customer specification, or controlled process cites it.

Absence of a printed standard in these plot PDFs is not evidence of noncompliance. PCB requirements commonly live in fabrication notes, stack-up drawings, CAD constraints, customer specifications, Gerber/ODB++/IPC-2581 jobs, BOMs, approved vendor lists, and quality plans that are not part of this sample.

## Grounded findings from the three PDFs

| File | Observed/inferred role | Pages | Native content | Extracted inventory |
|---|---|---:|---|---|
| `15007E_ADT.pdf` | Top assembly drawing (`ADT` filename inference) | 1 | vector geometry and text | 361 unique references |
| `15007E_ADB.pdf` | Bottom assembly drawing (`ADB` filename inference) | 1 | vector geometry and text | 688 unique references, including 375 test points |
| `15007E_--_LPL.pdf` | Layer/placement/assembly plot package | 13 | vector geometry and text | repeated top/bottom inventories plus four internal copper sheets |

The LPL package contains:

- 7 copper plots: `TOP`, `2C`, `3C`, `4C`, `5C`, `BOTTOM`, and mirrored `BOTTOM`.
- 3 component-placement plots: `bpTOP`, `bpBOTTOM`, and mirrored `bpBOTTOM` (printed as `bpMOTTOB`).
- 3 assembly plots: top, bottom, and mirrored bottom, with device number `01`.
- Plot metadata `A4L`, versions `1.54`/`1.55`, export user `kalidu2`, and timestamp `2025-12-01 02:41` on the LPL pages.
- Top marker `DMC2`, bottom marker `DMC1`, component/reference labels, board identifiers such as `1C15007E`, and dense bottom-side test-point labels.
- No raster image objects and thousands of vector primitives per populated sheet. Native vector extraction is therefore more precise than OCR.
- No explicit IPC, IEC, ISO, UL, JEDEC, VDA, or customer-standard citation in the supplied PDFs.
- No conventional revision table, controlled title block, BOM, net names, impedance table, stack-up/material table, drill legend, fabrication tolerance notes, or special-characteristic legend in this sample.

The physical component inventory should be counted from the canonical ADT and ADB sheets. Summing repeated LPL copper, placement, and assembly pages would multiply the same physical references.

## Information that layout processing should extract

### Document and plot identity

- board/project ID, source filename, source hash, PDF creator/producer, and page count
- page role, side, layer name/order, mirrored state, device/variant number, plot format/version, export user, and export timestamp
- coordinate frame, units, origin, page size, board orientation, and registration marks
- observed versus inferred field status and confidence
- revision/release status when present; otherwise an explicit missing-field result

### Board and layer geometry

- board outline, corners/arcs, slots, internal cut-outs, edge plating, card-edge contacts, mounting holes, tooling holes, and datum/registration features
- layer count and order; top, bottom, internal signal/plane, solder mask, paste, legend/silkscreen, adhesive, mechanical, route, and drill layers
- copper pours, keep-outs, no-route/no-place regions, exposed copper, thermal reliefs, teardrops, stitching vias, and shielding structures
- trace segments, widths, neck-downs, spacing, differential pairs, matched-length groups, return-path discontinuities, and high-current paths
- via type, padstack, finished hole, annular ring, tenting/filling/capping, microvia structure, aspect ratio, and stacked/staggered construction

The current PDFs support visual/vector geometry evidence but do not carry enough manufacturing semantics to prove most of these fields. Native CAM/CAD data is required for reliable units, nets, pad/via classes, and layer functions.

### Component and assembly content

- reference designator, prefix/category, side, centroid, rotation, footprint/package, outline/courtyard, polarity, pin 1, and height class
- connectors, switches, fuses, ICs, power devices, magnetics, polarized capacitors/diodes, mechanical parts, shields, heatsinks, and depanelization constraints
- duplicate, missing, malformed, hidden, mirrored, or unreadable reference labels
- label-to-footprint association and component-to-BOM reconciliation
- DMC/QR/serial marking position, orientation, keep-out, contrast, and readable payload where permitted
- fiducials, tooling targets, test points, probe side, accessibility, and test fixture constraints

### Manufacturing and quality content

- board class, material, thickness, copper weights, surface finish, solder-mask type/color, legend color, controlled impedance, and finished dimensions/tolerances
- fabrication notes, acceptance class, coupon requirements, serialization, date code, lot traceability, marking, cleanliness, conformal coating, and panelization
- special characteristics, safety/functional relevance, control-plan linkage, inspection method, sample rate, capability target, and reaction plan
- evidence links from every extracted claim to PDF coordinates or native CAM features

## Applicable standards map

The standard revision and customer addendum must be resolved from the controlled contract at execution time. Revisionless references below identify the standards family; they are not a declaration that a particular edition governs these files.

### PCB design and land patterns

| Standard/family | Governs | Training/rule use |
|---|---|---|
| IPC-2221 | Generic printed-board design | baseline conductor spacing, material, hole, thermal, documentation, and design-class concepts |
| IPC-2222 | Rigid organic printed-board sectional design | rigid-board construction, layer, hole, conductor, and mechanical design checks |
| IPC-2152 | Current-carrying capacity of conductors | high-current trace width, copper thickness, temperature-rise evidence; requires current and stack-up inputs |
| IPC-7351 family | Surface-mount land patterns | footprint geometry, courtyard, density level, toe/heel/side allowance checks |
| IEC 61188-5 series | Land-pattern design for surface-mount components | international land-pattern equivalence and package-specific checks |
| IPC-4761 | Protection of via structures | tented, plugged, filled, covered, capped via definition and drawing-note checks |
| IPC-7093 / IPC-7095 | Bottom-termination and BGA design/assembly | thermal-pad, via-in-pad, escape, inspection, rework, and process-risk checks |

### Fabrication, materials, and bare-board acceptance

| Standard/family | Governs | Training/rule use |
|---|---|---|
| IPC-6012 and automotive addenda | Qualification/performance for rigid printed boards | acceptance class, structural integrity, plating, conductor, annular-ring, cleanliness, and documentation checks |
| IPC-A-600 | Acceptability of printed boards | visual/internal defect taxonomy for board inspection training |
| IPC-4101 | Base materials for rigid and multilayer boards | laminate/prepreg slash-sheet, Tg, dielectric, flammability, and material declaration checks |
| IPC-4552 family | Electroless nickel/immersion gold finish | finish thickness and process specification checks when ENIG is called out |
| IPC-9252 | Electrical testing of unpopulated boards | continuity/isolation test coverage and test-record requirements |
| IPC-TM-650 | Printed-board test methods | links a required property to the controlled test method; not a standalone design limit |
| UL 796 | Printed-wiring boards | UL construction, recognition, marking, and safety-related board requirements |
| UL 94 | Flammability of plastic materials | laminate flammability classification checks when required by material/customer data |

### Assembly and workmanship

| Standard/family | Governs | Training/rule use |
|---|---|---|
| J-STD-001 | Requirements for soldered electrical/electronic assemblies | process/material/workmanship requirements and acceptance evidence |
| IPC-A-610 | Acceptability of electronic assemblies | visual defect classes for placement, soldering, polarity, damage, contamination, and marking |
| J-STD-020 / J-STD-033 | Moisture/reflow classification and handling | MSL, peak-temperature, floor-life, storage, bake, and traceability checks tied to BOM data |
| AEC-Q100 / AEC-Q200 | Automotive IC/passive qualification | BOM qualification evidence; these qualify components, not PCB routing by themselves |

### Manufacturing data and interchange

| Standard/format | Governs | Training/rule use |
|---|---|---|
| Gerber X2/X3 and Gerber Job | PCB image/layer transfer with attributes | exact layer identity, pads, vias, fiducials, net/component attributes, thickness and finish when supplied |
| IPC-2581 | Intelligent PCB/assembly manufacturing description | stack-up, features, nets, components, BOM, test and assembly data in one structured source |
| ODB++ | Intelligent CAD-to-CAM exchange | geometry, stack-up, components, nets and manufacturing attributes |
| IPC-D-356 | Bare-board electrical test information | pad/net connectivity and netlist comparison |

Ucamco describes Gerber as the de facto PCB design-data transfer format and states that layer files represent copper, solder mask, legend, drill, and route data; attributes can identify SMD pads, vias, fiducials, and nets. Those semantics are not recoverable with equal certainty from a rendered PDF.

### Automotive system, environment, EMC, and quality

| Standard/family | Governs | Training/rule use |
|---|---|---|
| IATF 16949 | Automotive quality-management system | change control, traceability, risk, supplier quality, process control, and records around the drawing |
| AIAG APQP/Control Plan/PPAP and VDA 6.3 | Product/process maturity and approval | link layout characteristics to DFMEA/PFMEA, control plan, inspection, capability, and submission evidence |
| ISO 16750-1 through -5:2023 | Road-vehicle E/E environmental conditions/tests | mounting-location electrical, mechanical, climatic, and chemical load evidence affecting layout/material design |
| ISO 26262, especially Parts 5 and 8 | Automotive functional safety hardware/supporting processes | safety-mechanism traceability, dependent-failure concerns, change/configuration control, and safety requirement allocation |
| ISO 21434 | Road-vehicle cybersecurity engineering | exposed debug/test interfaces, hardware security boundaries, traceability, and change-impact review |
| CISPR 25, ISO 11452 series, UN Regulation No. 10 | Vehicle EMC emissions/immunity | zoning, filtering, grounding, shielding, connector entry, return paths and test-result linkage |
| IEC 60068 series | Environmental tests | generic vibration, shock, temperature, humidity and other test evidence where invoked |
| IEC 62321, RoHS, REACH, ELV | Restricted-substance determination/compliance | laminate, finish, solder, component and declaration evidence; cannot be proven from layout pixels |

ISO currently lists the ISO 16750 parts as 2023 publications for road-vehicle E/E equipment and describes electrical, mechanical, climatic, and chemical loads. ISO lists the second edition of ISO 26262 as 2018 and under revision as of this research date; controlled projects must verify the governing edition.

## Rule catalogue

### Rules evaluable from the current PDFs

1. **Package completeness**: ADT, ADB, expected LPL pages, and expected page count are present.
2. **Page/layer classification**: every sheet has one role, side, layer, and mirrored state; unknown labels are blocked for review.
3. **Layer-sequence sanity**: `TOP`, internal copper sequence, and `BOTTOM` are complete and uniquely identified.
4. **Mirror sanity**: a mirrored plot must retain the same reference inventory as its unmirrored source side.
5. **Cross-export inventory**: ADT top references reconcile with top placement/assembly plots; ADB bottom references reconcile with bottom plots.
6. **Reference syntax**: labels match approved prefix/number patterns; merged labels are separated without treating board IDs as components.
7. **Reference uniqueness**: canonical ADT/ADB inventory contains no same-side duplicate designator unless explicitly permitted.
8. **Side assignment**: DMC1/DMC2, explicit labels, and ADT/ADB conventions agree.
9. **Test-point coverage inventory**: count and map all visible `TP` references by side and region.
10. **DMC presence**: expected side-specific DMC marker exists, is mapped, and has a high-resolution evidence crop.
11. **Export consistency**: plot format/version, user, timestamp, device number, board ID, page dimensions, and PDF producer are consistent where expected.
12. **Native-data quality**: detect raster-only pages, missing text, sparse text, excessive overlap, clipping, or an unreadable footer.

These are document-consistency checks, not electrical sign-off.

### Rules requiring native CAM/CAD, netlist, BOM, or controlled requirements

1. Minimum trace width/spacing, copper-to-edge, pad-to-mask, legend-to-pad, and component courtyard clearance.
2. Creepage/clearance by working voltage, material group, pollution degree, coating, altitude, and customer safety requirement.
3. Annular ring, drill-to-copper, finished hole, slot, aspect ratio, microvia, via-in-pad, and via protection.
4. Differential impedance, pair spacing/skew, length matching, topology, stubs, termination, and reference-plane continuity.
5. Current density, voltage drop, thermal rise, copper weight, neck-down, thermal relief, and heat spreading.
6. EMC zoning, connector filtering, return-current path, split-plane crossing, shielding, stitching-via spacing, and loop area.
7. Decoupling capacitor proximity and power/ground connection quality using schematic/net semantics.
8. Component polarity, pin-1 orientation, rotation, footprint/BOM match, do-not-fit state, alternate part, and package height.
9. Fiducial count/geometry, paste reduction, solder-mask web, tombstoning risk, BGA escape, and manufacturability against supplier capability.
10. Test coverage and probe accessibility using nets, fixture rules, keep-outs, and ICT/flying-probe strategy.
11. Board outline dimensions/tolerances, stack-up, material, surface finish, impedance coupon, panel rails/tabs, and depanelization stress.
12. Functional-safety, cybersecurity, special-characteristic, PPAP, environmental, substance, and regulatory compliance.

The rules engine must return `not_evaluable` when required inputs are absent. It must never infer a pass from a visually plausible PDF.

## Training use cases

### Document intelligence

- classify PCB layout versus mechanical product drawing
- classify page role/layer/side/mirror state
- extract plot metadata and detect missing controlled-document fields
- technical NER for reference designators, test points, DMC markers, board IDs, layer IDs, notes, and standard citations
- associate every extracted token with a coordinate region and source method

### Vision and geometry

- detect board outline, holes, cut-outs, fiducials, DMC blocks, connectors, large packages, footprints, pads, vias, traces, pours, keep-outs, and zones
- associate labels with physical footprints in dense and rotated regions
- register top/bottom, mirrored, copper, placement, and assembly views into one board coordinate system
- tile dense pages for small-object learning while retaining page and board coordinates

### Engineering automation

- reconcile ADT/ADB against LPL placement and assembly plots
- reconcile layout references against BOM, pick-and-place, schematic, netlist, and approved variants
- detect change between revisions at token, component, route, copper, hole, and note level
- generate DFM/DFT checklists, inspection plans, first-article reports, PPAP evidence indexes, and human-review queues
- create a searchable graph linking board, layer, component, pin, net, test point, rule, standard, defect, revision, and evidence
- prioritize high-risk power, communication, safety, test, connector, and marking regions for review

### Quality and manufacturing analytics

- component/test-point density maps and side balance
- recurring DFM violation and escape analysis by board family, supplier, package, and rule
- inspection coverage and false-call analysis
- release completeness, stale-export, and cross-document mismatch detection
- supplier capability comparison without exposing proprietary source data outside the controlled workspace

## Annotation and dataset rules

1. Split train/validation/test by board program and revision, never by page from the same board. The 15 current sheets are one board family and would cause severe leakage if split independently.
2. Keep native point coordinates as ground truth and derive pixel/normalized boxes for each render or tile. Record the transform.
3. Preserve original PDF, extracted text, full render, crop, page metadata, and extractor version for reproducibility.
4. Label observed, inferred, and applicable facts separately. Do not train “applicable standard” as if it were a printed citation.
5. Treat top, bottom, and mirrored views as related examples, not independent physical inventories.
6. Include hard negatives: board IDs resembling component labels, concatenated labels, pin numbers, rotated text, internal layers with no references, and mirrored/reversed labels.
7. Use multi-resolution data: full-page context plus overlapping high-resolution tiles for small labels, vias, and pads. Keep the vector source as the precision authority.
8. Human-verify low-confidence prefix semantics (`CK`, `ST`, `MV`, `AD`, and context-dependent `T`) before using categories as supervised labels.
9. Store customer rules as versioned data with units, applicability conditions, severity, and source; do not bury numeric limits in model prompts or code.
10. Protect the drawings as confidential engineering data. Do not send source pages or derived crops to external services without authorization.

## Precision and validation strategy

- Prefer PDF vector text and geometry. Use OCR only for raster-only pages or rasterized annotations.
- Render full pages at 300 DPI for evidence and at higher DPI for tiny marking crops; extraction coordinates remain in PDF points.
- Add 1024- to 1536-pixel overlapping tiles for object detection rather than downscaling an entire dense board into one training image.
- Validate inventory parity across ADT/ADB, placement plots, assembly plots, and mirrored copies.
- Measure token precision/recall by prefix and by density zone, not only document-level accuracy.
- Evaluate side/mirror/layer classification as exact-match fields.
- Evaluate object detection by class and size band; tiny test points and reference labels need separate metrics.
- Require source-region evidence and a human gate for compliance, safety, regulatory, or release decisions.

## Recommended next inputs

For meaningful electrical and manufacturing rule generation, request the controlled fabrication package alongside the PDFs:

- native Gerber X2/X3 plus Gerber Job, or IPC-2581/ODB++
- Excellon/route data and drill/tool table
- stack-up, impedance table, fabrication drawing/notes, material and finish specification
- IPC-D-356 or CAD netlist, schematic, and design-rule report
- BOM, centroid/pick-and-place, approved alternates, and do-not-fit list
- panel drawing, stencil/paste data, assembly notes, test-point/net list, and test strategy
- revision/ECO history, customer-specific requirements, DFMEA/PFMEA, control plan, and special-characteristic list

## Sources consulted

- Global Electronics Association (IPC), standards overview and current-document status resources: https://www.electronics.org/ipc-standards
- Global Electronics Association, IPC-TM-650 test methods entry linked from the standards portal: https://www.electronics.org/test-methods
- ISO catalogue search, ISO 16750 series (2023): https://www.iso.org/search.html?q=ISO%2016750
- ISO catalogue, ISO 26262-1:2018 scope and lifecycle: https://www.iso.org/standard/68383.html
- Ucamco, Gerber format description and specification resources: https://www.ucamco.com/en/gerber
- Eurocircuits, PCB design-for-manufacture guidelines and metric-data practice: https://www.eurocircuits.com/pcb-design-guidelines/

Standards text is controlled by its publisher. This research summarizes scope only; engineering limits must be read from licensed/current standards and the governing customer contract.