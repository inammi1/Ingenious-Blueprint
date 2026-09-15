# PLAN — Ingenious Blueprint v1

Implements [SPEC.md](SPEC.md). Execution methodology: **GSD** (spec → plan → tasks → TDD → fresh-context review → verify → remember), driven by **ECC** agents, skills and hooks.

---

## 0. Operating Model — how we get it right the first time

Every task passes the same gate sequence. No task is "done" until all five are green.

```
 ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
 │ G1 SPEC  │→ │ G2 RED   │→ │ G3 GREEN │→ │ G4 REVIEW│→ │ G5 VERIFY│
 │ traced   │  │ failing  │  │ impl     │  │ fresh    │  │ gates +  │
 │ to REQ   │  │ test     │  │ passes   │  │ context  │  │ eval     │
 └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘
   spec-miner    tdd-guide     tdd-guide     code-reviewer  verification-loop
                                             python-reviewer eval-harness
                                             silent-failure- delivery-gate
                                             hunter
```

- **G1** Task cites its REQ-IDs. No REQ, no code.
- **G2** A failing test exists and its failure output is captured as evidence.
- **G3** Minimum implementation to pass. No speculative generality.
- **G4** Reviewed by an agent that did **not** write the code (`code-reviewer`, `python-reviewer`, `silent-failure-hunter`, `security-reviewer` as applicable).
- **G5** `verification-loop` (lint + types + tests + build) **and** `eval-harness` accuracy metrics show no regression vs. the recorded baseline.

Outcomes of every gate are written to the **ECC Memory Vault** (`unified-memory`) so later sessions and agents inherit the context instead of rediscovering it.

---

## 1. ECC Agent & Skill Assignment

### Agents (from `C:\Users\inammi1\Downloads\ECC\agents`)

| Agent | Assigned to |
|---|---|
| `planner` | Phase decomposition, task ordering, dependency graph |
| `architect` / `code-architect` | Package boundaries, ports & adapters, data model |
| `spec-miner` | Mine REQs and engineering constraints out of `.planning/research/*` and the drawings themselves |
| `tdd-guide` | Drives G2→G3 for every extraction, rule and API task |
| `python-reviewer` | Typing, packaging, idiom, dependency hygiene |
| `silent-failure-hunter` | The single highest-value agent here — regex dropouts, swallowed OCR failures, empty-crop passes, `not_evaluable` masquerading as `pass` |
| `code-reviewer` | Fresh-context review at G4 |
| `type-design-analyzer` | Pydantic/dataclass model design for the memory map |
| `database-reviewer` | Schema, indices, migration safety |
| `security-reviewer` | IP protection, egress control, upload handling, audit log |
| `performance-optimizer` | PyMuPDF rendering, 400 MPx image handling, parallelism |
| `react-reviewer` / `typescript-reviewer` | Frontend quality |
| `a11y-architect` | REQ-066 keyboard + WCAG 2.1 AA review workflow |
| `refactor-cleaner` | Retiring the POC scripts without losing behaviour |
| `doc-updater` | Keeps `.planning` and API docs synchronised with reality |
| `e2e-runner` | Playwright review-workflow journeys |

### Skills (from `C:\Users\inammi1\Downloads\ECC\skills`)

| Skill | Use |
|---|---|
| `unified-memory` | Durable cross-session/cross-agent context; the project's own memory substrate |
| `eval-harness` | Accuracy benchmark for extraction — the core quality instrument |
| `verification-loop` | G5 build/type/test/lint gate |
| `delivery-gate` | Release readiness gate per phase |
| `production-audit` | Pre-ship "what breaks in prod" pass |
| `architecture-decision-records` | Every irreversible choice recorded as an ADR |
| `python-patterns`, `python-testing` | Backend standards |
| `fastapi-patterns`, `api-design` | API layer |
| `e2e-testing` | Review workflow journeys |
| `docker-patterns` | Air-gapped deployment artefact |
| `database-migrations` | Schema evolution |
| `security-review`, `gateguard` | Egress control + destructive-command guard |
| `benchmark`, `benchmark-methodology` | NFR-04 performance evidence |
| `living-docs-governance` | Docs that cannot silently rot |
| `ai-regression-testing` | Guard extraction accuracy against model/config drift |
| `quality-nonconformance` | Findings taxonomy aligned to IATF 16949 severity |
| `product-lens`, `product-capability` | Feature framing, positioning vs. the 8 competitors |
| `market-research` | Continued competitive tracking |
| `iterative-retrieval` | Context-efficient exploration of the large drawing corpus |

---

## 2. Target Architecture

Ports-and-adapters. The domain (memory map + rules) never imports OCR, HTTP, or a renderer.

```
apps/
  api/                    FastAPI — HTTP adapter
  web/                    Next.js + TS + Tailwind + shadcn/ui
  worker/                 background jobs (render, OCR, extract, validate)

packages/ (python, src-layout)
  blueprint-core/         settings, logging, errors, content-addressed store
  blueprint-domain/       Product/Assembly/Part/Characteristic/Document/Evidence
                          + rules engine  (ZERO I/O dependencies)
  blueprint-ingest/       PDF/TIFF normalisation, page render, vector detection
  blueprint-extract/      anchor detection, OCR pipeline, field parsers
  blueprint-pcb/          vector PCB extraction (port of extract_layout_drawings)
  blueprint-memory/       persistence + ECC Memory Vault bridge
  blueprint-export/       xlsx / docx / pptx generators
  blueprint-viz/          VisualizationProvider port
                            adapters/local_renderer.py      (default, offline)
                            adapters/higgsfield_renderer.py (opt-in, gated)

evals/                    eval-harness: fixtures, ground truth, metrics, baselines
.planning/v1/             SPEC, PLAN, ADRs, DECISIONS
```

### Key design rules
1. **Domain purity.** `blueprint-domain` imports nothing but stdlib + pydantic. Rules are testable without a PDF.
2. **Evidence is structural, not optional.** An extracted value that cannot produce a bbox + crop is not a valid value.
3. **Confidence everywhere.** Every field: `value | bbox | page | crop_ref | confidence | method | verified_by`.
4. **Egress is a capability.** A single `EgressPolicy` object is the only thing that can permit an outbound call. Default `DENY_ALL`.
5. **No absolute paths.** Tesseract, Poppler and data roots resolve via settings + auto-discovery.

---

## 3. Phases, Tasks and Traceability

### Phase 0 — Make it real (blocker; nothing else can start)
*Current repo cannot run: no venv, no deps, Python 3.13 without `pytest`/`PyMuPDF`, hardcoded `C:\Program Files\Tesseract-OCR\tesseract.exe`, and logs referencing another machine's user profile.*

| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T0.1 | `pyproject.toml`, src-layout, pinned deps, dev extras, `uv`/venv bootstrap | NFR-06 | `python-reviewer`, `python-patterns` |
| T0.2 | `blueprint-core` settings: env-driven config, Tesseract/Poppler auto-discovery, no absolute paths | REQ-004, NFR-06 | `code-architect` |
| T0.3 | Structured logging + typed error hierarchy; quarantine path for unreadable files | REQ-005, NFR-07 | `silent-failure-hunter` |
| T0.4 | Ruff + mypy strict + pytest + coverage wired; `verification-loop` script | NFR-06 | `verification-loop` |
| T0.5 | CI pipeline running the full gate on every change | — | `delivery-gate` |
| T0.6 | `ecc memory init --scope project`; record ADR-000 and the decision log | REQ-022 | `unified-memory`, `architecture-decision-records` |
| T0.7 | **Characterisation tests** pinning current POC behaviour before any refactor | REQ-015 | `tdd-guide` |

**Exit:** clean clone → one command → tests pass → existing POC outputs reproduced byte-identically.

---

### Phase 1 — Eval harness & ground truth (must precede extraction work)
*We cannot claim "improved accuracy" without a baseline. This phase creates the instrument.*

| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T1.1 | Ground-truth fixture format + annotation of the 4 product drawings (title block, standards, SC counts, revision rows) | REQ-042 | `eval-harness` |
| T1.2 | Metrics: field accuracy, SC recall/precision, standards recall/precision, bbox IoU, reproducibility hash | §10 | `eval-harness`, `benchmark-methodology` |
| T1.3 | `evals/baseline.json` — record today's real numbers, including the 3 SC checksum failures | — | `eval-harness` |
| T1.4 | Regression gate: any drop vs. baseline fails the build | NFR-03 | `ai-regression-testing`, `delivery-gate` |

**Exit:** `pytest evals/` prints a scorecard; the baseline is committed and immutable.

---

### Phase 2 — Domain model & rules engine
| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T2.1 | Typed domain: `Product`, `Assembly`, `Part`, `Characteristic`, `Document`, `Evidence`, `Finding` | REQ-020 | `type-design-analyzer` |
| T2.2 | Declarative rule framework + registry + `not_evaluable` semantics | REQ-030, REQ-033 | `tdd-guide`, `silent-failure-hunter` |
| T2.3 | Port existing 9 rules with tests | REQ-031 | `refactor-cleaner` |
| T2.4 | New cross-document rules `PROD-BOM-001`, `PROD-REV-001`, `PROD-STD-001`, `PROD-SC-002` | REQ-032 | `tdd-guide` |
| T2.5 | Findings severity taxonomy (Critical / Major / Minor / Observation) | REQ-030 | `quality-nonconformance` |

**Exit:** rules run against in-memory fixtures with zero I/O; 100% branch coverage on rule logic.

---

### Phase 3 — Extraction engine (the accuracy work)
| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T3.1 | Ingestion: PDF/TIFF normalise, vector-page detection, page render, content-addressed store | REQ-001, REQ-003, REQ-004 | `performance-optimizer` |
| T3.2 | Drawing-role classifier with confidence + human override | REQ-002 | `tdd-guide` |
| T3.3 | **Anchor-based region detection** — keyword landmarks + ruling-line detection; fixed-crop fallback marked `low_confidence` | REQ-010 | `tdd-guide`, `silent-failure-hunter` |
| T3.4 | Bilingual OCR (`eng+deu`), language pack shipped in the image | REQ-011 | `docker-patterns` |
| T3.5 | Multi-DPI confidence escalation | REQ-012 | `performance-optimizer` |
| T3.6 | Field parsers: title block, revision rows, parts list rows, notes, standards, SC/IC, datums, dimensions+tolerances | REQ-014 | `tdd-guide` |
| T3.7 | Evidence envelope on every field (bbox, crop, confidence, method) | REQ-013 | `type-design-analyzer` |
| T3.8 | Determinism harness — repeated runs hash-identical | REQ-015, NFR-03 | `eval-harness` |
| T3.9 | Port PCB vector extraction into `blueprint-pcb` behind the same evidence contract | REQ-003 | `refactor-cleaner` |

**Exit:** eval scorecard meets the §10 targets; every improvement is a measured delta, not an assertion.

---

### Phase 4 — Product Memory Map
| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T4.1 | Persistence schema + migrations (SQLite dev / PostgreSQL prod) | REQ-022 | `database-reviewer`, `database-migrations` |
| T4.2 | Graph assembly: documents → product tree | REQ-020 | `code-architect` |
| T4.3 | **BOM resolver** — parts-list callout ↔ child drawing matching, with `matched` / `unmatched_callout` / `orphan_drawing` reporting | REQ-021 | `tdd-guide`, `silent-failure-hunter` |
| T4.4 | ECC Memory Vault bridge (`ecc.memory.v1` documents per product/revision) | REQ-022 | `unified-memory` |
| T4.5 | Revision model + diff API, with SC/statutory change escalation | REQ-023, UC-07 | `tdd-guide` |
| T4.6 | Query layer for UC-06 | UC-06 | `api-design` |

**Exit:** one product folder in → complete traversable memory map out, with an explicit unmatched report.

---

### Phase 5 — API, workers, review workflow
| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T5.1 | FastAPI app, OpenAPI, error contract, pagination | REQ-060 | `fastapi-patterns`, `api-design` |
| T5.2 | Background job runner + status/progress/cancel | REQ-060, NFR-07 | `code-architect` |
| T5.3 | Review & correction endpoints; immutable versioned correction events | REQ-040 | `tdd-guide` |
| T5.4 | Verification state machine — blocks `verified` while `fail` or unreviewed `low_confidence` remain | REQ-041 | `silent-failure-hunter` |
| T5.5 | Corrections → eval fixtures feedback loop | REQ-042 | `eval-harness` |
| T5.6 | AuthN/AuthZ, audit log, encryption at rest, upload hardening, `EgressPolicy` enforcement | NFR-01, NFR-05 | `security-reviewer`, `gateguard` |

**Exit:** full review cycle exercised end-to-end via API tests.

---

### Phase 6 — Industrial-grade UI/UX
Design language: dark-first engineering console — dense, calm, high-contrast, zero decoration that costs a reviewer a click. Innovation goes into the *interaction*, not the chrome.

| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T6.1 | Next.js + TS + Tailwind + shadcn/ui shell, design tokens, dark/light | REQ-061 | `react-reviewer`, `typescript-reviewer` |
| T6.2 | **Deep-zoom drawing canvas** (OpenSeadragon/tiled) with extraction overlays; click a field → viewer flies to its source region | REQ-062 | `react-reviewer` |
| T6.3 | **Product tree graph canvas** (React Flow) — parent/child/PCB/mfg, SC heat overlay, click-through to evidence | REQ-063 | `react-reviewer` |
| T6.4 | Review cockpit — split evidence/value pane, confidence colouring, keyboard-first accept/correct/flag | REQ-040, REQ-066 | `a11y-architect` |
| T6.5 | Findings dashboard — severity, filter, bulk triage | REQ-065 | `react-reviewer` |
| T6.6 | Revision diff view — side-by-side with SC escalation banner | REQ-064 | `react-reviewer` |
| T6.7 | Export centre — template pick, preview, watermark, download | REQ-050, REQ-051 | `react-reviewer` |
| T6.8 | Playwright journeys for the full review workflow | UC-05 | `e2e-runner`, `e2e-testing` |
| T6.9 | WCAG 2.1 AA + full keyboard audit | REQ-066 | `a11y-architect`, `click-path-audit` |

**Signature UX moves (the "catchy" part, all functional):**
- **Evidence-on-hover** — hovering any extracted value ghosts its source crop inline. Trust is the product.
- **Confidence as colour temperature** across the whole app; a reviewer sees risk before reading a number.
- **Keyboard-first triage** — `J`/`K` traverse fields, `A` accept, `C` correct, `F` flag. Hours-long sessions without a mouse.
- **Product tree as the home screen**, not a file list. The product is the object, not the document.

---

### Phase 7 — Export, packaging, production readiness
| ID | Task | REQ | Agents/Skills |
|---|---|---|---|
| T7.1 | xlsx/docx/pptx generators from verified data only, watermarked | REQ-050, REQ-051 | `tdd-guide` |
| T7.2 | Air-gapped Docker artefact: Python, Tesseract + `eng`/`deu`, Poppler, offline wheelhouse | NFR-01, NFR-06 | `docker-patterns` |
| T7.3 | Egress assertion test — default build proves zero outbound calls | NFR-01 | `security-reviewer`, `gateguard` |
| T7.4 | Performance benchmark evidence for NFR-04 | NFR-04 | `benchmark` |
| T7.5 | `production-audit` pass + remediation | — | `production-audit` |
| T7.6 | Dependency/supply-chain scan | NFR-05 | `security-ioc-scan`, AgentShield |
| T7.7 | Install/admin/reviewer documentation | — | `doc-updater`, `living-docs-governance` |

**Exit:** `delivery-gate` green. v1 shippable.

---

### Phase 8 (v2 track) — Visualization & 3D, designed but deferred
| ID | Task | Notes |
|---|---|---|
| T8.1 | `VisualizationProvider` port + `LocalRenderer` | Offline default |
| T8.2 | `HiggsfieldRenderer` adapter — sanitised assets, per-render approval, logged, disabled in air-gapped builds | SPEC §7 |
| T8.3 | CadQuery/OpenCASCADE parametric reconstruction → STEP | UC-10 |
| T8.4 | Exploded view + assembly sequence | UC-11 |
| T8.5 | Fitment envelope & clearance checks | UC-12 |
| T8.6 | FEA/thermal simulation handoff | UC-13 |
| T8.7 | Gerber X2/X3 + IPC-D-356 CAM rules | UC-15, spec exists |

---

## 4. Dependency Order

```
P0 ──▶ P1 ──▶ P2 ──▶ P3 ──▶ P4 ──▶ P5 ──▶ P6 ──▶ P7 ──▶ P8(v2)
              └──────────────┘
              P2 and P3 parallelisable once P1's baseline exists
```

P0 and P1 are hard blockers. Building extraction improvements before the eval harness exists is precisely how a project ends up with "multiple tries".

---

## 5. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Incomplete product tree sample data (OI-1) | Cannot validate UC-02 | Synthetic fixtures now; re-validate immediately on real data arrival |
| Anchor detection fails on unseen customer templates | Accuracy regression | Confidence + `low_confidence` fallback + human review; never silent |
| Air-gapped dependency installation | Cannot deploy | Offline wheelhouse in the Docker artefact (T7.2); confirm OI-5 early |
| 400 MPx TIFF memory blowup | Crash in prod | Tiled/streamed rendering + explicit limits (T3.1) |
| Scope creep into 3D before v1 ships | Nothing ships | 3D is Phase 8, gated behind v1 `delivery-gate` |
| Competitors ship product-tree features | Moat erodes | `market-research` re-run each phase gate |
| OCR/model config drift silently degrades accuracy | Undetected quality loss | `ai-regression-testing` + immutable baseline |

---

## 6. What I need from you

**Blocking:**
1. **OI-1** — the complete drawing set for one product (parent + children + PCB + manufacturing). You said partially available; send what exists now, the rest as it arrives.
2. **OI-3** — the official Word/Excel/PPTX controlled templates.
3. **OI-4** — the authoritative SC/CC definition document (customer-specific).

**Needed before Phase 7:**
4. **OI-2** — deployment host spec (OS, cores, RAM, GPU).
5. **OI-5** — whether an internal package registry / offline wheelhouse exists.
6. Confirmation of whether Tesseract may be replaced by a stronger offline OCR engine (PaddleOCR / Surya / docTR) — materially affects the §10 accuracy targets.

**Non-blocking but valuable:**
7. 2–3 real reviewer workflows to shadow (what a quality engineer actually does today, click by click).
8. Higgsfield account/API access **only if** a non-air-gapped marketing build is actually wanted.

---

## 7. Answers to the questions asked

- **How do we begin?** Phase 0, task T0.1. The repo does not currently run; that is fixed before anything else.
- **Is a plan ready?** Yes — [SPEC.md](SPEC.md) + this document.
- **What will we implement?** Phases 0–7 for v1 (memory map + extraction + rules + API + UI + export + air-gapped packaging). Phase 8 (3D/Higgsfield) is designed-for and deferred.
- **What use cases?** UC-01 … UC-09 in v1; UC-10 … UC-15 in v2.
- **Market checked?** Yes, verified 2026-09-15 — SPEC §2. Eight live competitors; all single-drawing and cloud-only. The moat is product-tree + air-gapped + PCB + auditable HITL.
- **Industrial-grade, innovative UI?** Yes — Phase 6, with the four signature interaction moves.
- **Is the requirement clear?** Yes, apart from OI-1 … OI-5.
- **Is the current project robust enough?** **No.** It is a demo-grade POC: it cannot run from a clean clone, has machine-specific absolute paths, 3 of 4 SC checksums fail, title-block parsing succeeds fully on 1 of 4 drawings, the CAM parser is stubs, and there is no eval harness, CI, typing or API. Phases 0–1 exist precisely to fix that foundation before any feature work.
- **Right the first time?** Enforced by the G1–G5 gate sequence, the immutable eval baseline, fresh-context review by a non-authoring agent, and `silent-failure-hunter` on every extraction and rule path.
