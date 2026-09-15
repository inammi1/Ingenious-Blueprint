# START HERE — Ingenious Blueprint

> **This file is the entry point.** Open it first on any machine. It carries the full
> project context, the locked decisions, the verified current state, and the exact
> next action. Read top to bottom once, then execute §2 and §7.

**Handoff written:** 2026-09-15 · **From:** office PC (`inammi1`) · **To:** personal PC (`nazme`)
**Repo:** `https://github.com/inammi1/Ingenious-Blueprint.git` (private)

---

## ⚠️ 0. Read this before anything else

This repository contains **real proprietary supplier/OEM drawings** — Hella GmbH & Co. KGaA,
Suzuki/Maruti, NSK, TATA. See `data/drawings/raw/` and `data/training data/`.

- The repo **must remain private**. Never make it public. Never fork it publicly.
- Never upload these drawings to any cloud AI service, public model API, or paste them into a
  hosted chat tool.
- The project's own [.planning/STATE.md](.planning/STATE.md) records: *"treat as confidential;
  do not transmit externally beyond this workspace's intended use."*
- This was pushed at the repository owner's explicit instruction and accepted risk
  (see [.planning/v1/DECISIONS.md](.planning/v1/DECISIONS.md) D-013).

If this repo was ever exposed publicly, treat it as an IP incident, not a git mistake.

---

## 1. What this project is

**Ingenious Blueprint — Product Drawing Intelligence Platform.**

Turn a folder of drawings for **one product** (parent assembly + child parts + PCB fab/assembly +
manufacturing drawings) into a single **queryable, auditable Product Memory Map**, with
evidence-linked extraction, cross-document validation, and an industrial-grade review UI.

**The moat** (verified against 8 live competitors on 2026-09-15 — Werk24, Glypad, AxioExtract,
DrawingHub, Draft AI, Apryse, CoLab, qualityengineer.ai):

| # | Differentiator | Why it wins |
|---|---|---|
| D1 | **Product-level memory map** | Every competitor extracts *a drawing*. We build *a product*. |
| D2 | **Air-gapped / on-prem** | Every competitor is cloud SaaS. OEM IP often cannot leave the network. |
| D3 | **PCB + CAM layer** | No mechanical-drawing vendor parses Gerber/IPC-D-356. We already extract PCB vectors. |
| D4 | **Evidence-first, human-in-the-loop** | Built for IATF 16949 audit. Explicitly rejects competitor Draft AI's "no manual review". |
| D5 | **Cross-document validation** | SC checksum, BOM↔child parity, PCB↔enclosure parity. Findings, not just fields. |

Full detail: **[.planning/v1/SPEC.md](.planning/v1/SPEC.md)**

---

## 2. Bootstrap a fresh machine

### 2.1 Prerequisites

| Tool | Version | Check |
|---|---|---|
| Python | **3.12.x** (not 3.13 — PyMuPDF/pytesseract wheels lag) | `py -3.12 --version` |
| Git | any recent | `git --version` |
| Node.js | ≥ 20 (for ECC + the future Next.js frontend) | `node -v` |
| Tesseract OCR | 5.x, **with `eng` and `deu` language packs** | `tesseract --version` |

Tesseract for Windows: install the UB-Mannheim build and **tick German (`deu`) during setup**.
The current POC hardcodes `C:\Program Files\Tesseract-OCR\tesseract.exe` — Phase 0 task **T0.2**
removes that. Until then, install to the default location.

### 2.2 Clone and create the environment

```powershell
git clone https://github.com/inammi1/Ingenious-Blueprint.git
cd Ingenious-Blueprint

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pytest          # not yet in requirements.txt — fixed by T0.1
```

### 2.3 Verify the POC still runs

```powershell
python scripts/poc_extract.py
python scripts/extract_layout_drawings.py --input-dir "data/training data" --glob "15007E_*.pdf" --dpi 150
python -m pytest tests -q
```

Expected: `8 passed`, and regenerated JSON under `memory/`.
If this fails, that **is** Phase 0 — don't work around it, fix it (§7).

### 2.4 Install ECC (the agent harness we're building with)

```powershell
git clone https://github.com/affaan-m/ECC.git C:\Tools\ECC
cd C:\Tools\ECC
npm install --no-audit --no-fund
npm link                    # puts `ecc` on PATH
ecc welcome                 # verify
```

Behind a corporate proxy, resolve and export it first:

```powershell
$p = [System.Net.WebRequest]::GetSystemWebProxy().GetProxy([Uri]"https://github.com").AbsoluteUri
$env:HTTP_PROXY = $p; $env:HTTPS_PROXY = $p
```

Then initialise the project memory vault **inside this repo**:

```powershell
cd <path-to>\Ingenious-Blueprint
ecc memory init --scope project
```

ECC version pinned for this project: **2.2.1**.

---

## 3. Resume the AI session

Paste this into Copilot Chat / Claude Code on the new machine:

> Read `START-HERE.md`, `.planning/v1/SPEC.md`, `.planning/v1/PLAN.md` and
> `.planning/v1/DECISIONS.md` in full. We are building Ingenious Blueprint using the GSD
> methodology executed through ECC agents and skills (ECC is installed at `C:\Tools\ECC`).
> All v1 decisions D-001…D-013 are locked — do not relitigate them.
> Current position: **Phase 0 is not started. Begin at task T0.1.**
> Enforce the G1–G5 gate sequence on every task. Do not write implementation code before a
> failing test exists. Do not make accuracy claims before the Phase 1 eval baseline exists.

---

## 4. Repository map

```
START-HERE.md                 ← you are here
requirements.txt              incomplete — pytest missing (T0.1 fixes)

.planning/
  PROJECT.md                  original charter (still valid)
  ROADMAP.md                  original 4-hour POC roadmap (superseded by v1/PLAN.md)
  REQUIREMENTS.md
  STATE.md                    evidence-based POC results — read this for ground truth
  WORKSTREAMS-SUMMARY.md      the two parallel tracks
  research/
    DOMAIN-RESEARCH.md        automotive drawing domain knowledge
    DRAWING-SCHEMA.json       product drawing field contract
    LAYOUT-DRAWING-SCHEMA.json PCB field contract
    LAYOUT-DRAWING-RESEARCH.md 24 validation rules + standards map
    PRODUCT-DRAWING-LEARNING.md
    GERBER-CAM-PARSER-SPEC.md 350-line CAM spec (v2 / Phase 8)
  v1/                         ◀── THE CURRENT PLAN
    SPEC.md                   requirements, market, use cases, REQ-IDs
    PLAN.md                   phases, tasks, ECC agent/skill mapping, gates
    DECISIONS.md              immutable decision log

scripts/                      POC — to be refactored into packages/ in Phase 0–3
  poc_extract.py              product drawing OCR pipeline
  enhance_poc_extract.py      SC checksum (working) + Phase 2 stubs
  extract_layout_drawings.py  PCB vector extraction (working well)
  parse_cam_data.py           CAM parser — STUBS ONLY, v2
  scan_titleblock_region.py, convert_previews.py
  create_*_.py, record_poc_execution.py   pitch/evidence media generators

data/
  drawings/raw/               7 source drawings (PROPRIETARY)
  drawings/processed/         OCR text, view snips, previews
  training data/              PCB PDFs + extracted archives

memory/
  drawing_graph/*.json        per-drawing extracted records
  project_summary/*.json      cross-drawing rollups

exports/                      POC evidence pack, pitch deck, execution videos
tests/                        8 tests — thin
```

---

## 5. Verified current state (measured 2026-09-15, not assumed)

**The project is a demo-grade POC. It is not robust.** Evidence:

| Finding | Evidence |
|---|---|
| Repo does not run from a clean clone | No venv; `pytest`, `PyMuPDF`, `pytesseract` absent under Python 3.13 |
| Machine-specific absolute paths | `pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"` in [scripts/poc_extract.py](scripts/poc_extract.py); `C:\Users\nazme\...` baked into [exports/poc_execution/POC_Execution_Log.txt](exports/poc_execution/POC_Execution_Log.txt) |
| SC checksum fails on 3 of 3 evaluable drawings | `SC_L: expected 8, found 3` · `SC_F: expected 46, found 17` · `SC_L 6→4, SC_F 6→4` |
| Title-block parsing fully correct on 1 of 4 | Heatsink drawing returned `"Size x [ym]"` as the title |
| Fixed fractional crop regions | `title_block: (0.60, 0.78, 1.0, 1.0)` — breaks across customer templates |
| No German OCR | `deu.traineddata` not installed; bilingual EN/DE notes unparsed |
| CAM parser is stubs | [scripts/parse_cam_data.py](scripts/parse_cam_data.py) has no real Gerber tokenizer |
| No eval harness, CI, typing, linting, or API | — |

**What genuinely works well and must not be regressed:**
- PCB vector extraction — 15 pages, 1049 unique references, **7 pass / 1 not_evaluable**
- Standards citation detection — 14 codes correctly found on the heatsink drawing
- `validate_sc_checksum()` in [scripts/enhance_poc_extract.py](scripts/enhance_poc_extract.py) — the
  logic is sound; the *inputs* (OCR quality) are what fail
- `not_evaluable` handled honestly as a distinct outcome

---

## 6. Locked decisions (do not relitigate)

| # | Decision |
|---|---|
| D-001 | v1 = Product Memory Map + robust extraction + web UI. **3D/CAD/simulation deferred to v2.** |
| D-002 | FastAPI backend + Next.js/TypeScript/Tailwind/shadcn-ui frontend |
| D-003 | **Air-gapped by default — zero outbound calls in the default configuration** |
| D-004 | Higgsfield allowed only via a gated, opt-in `VisualizationProvider` adapter: sanitised non-IP assets, per-render human approval, marketing output only, never engineering evidence |
| D-005 | Methodology = GSD, executed through ECC agents/skills |
| D-006 | **Eval harness + immutable baseline (Phase 1) before any extraction work (Phase 3)** |
| D-007 | Phase 0 blocks everything until the repo runs from a clean clone |
| D-008 | Domain layer has zero I/O dependencies |
| D-009 | A value without a bbox + source crop is not a valid value |
| D-010 | `not_evaluable` is first-class and never reported as `pass` |
| D-011 | Only a partial product tree exists — UC-02 is synthetic-fixture-validated until real data arrives |
| D-012 | OCR engine choice (Tesseract vs PaddleOCR/Surya/docTR) **open**, decided on Phase 1 evidence |
| D-013 | Proprietary drawing data pushed to a private repo at owner's explicit accepted risk |

Full rationale: [.planning/v1/DECISIONS.md](.planning/v1/DECISIONS.md)

---

## 7. ▶ START HERE — the next action

**Phase 0 — "Make it real". Nothing else may start until this is green.**

| Task | What | Status |
|---|---|---|
| **T0.1** | `pyproject.toml`, src-layout, pinned deps incl. `pytest`, dev extras, venv bootstrap | ☐ **← START** |
| T0.2 | `blueprint-core` settings: env-driven config, Tesseract/Poppler auto-discovery, **no absolute paths** | ☐ |
| T0.3 | Structured logging + typed error hierarchy + quarantine path for unreadable files | ☐ |
| T0.4 | Ruff + mypy strict + pytest + coverage; `verification-loop` script | ☐ |
| T0.5 | CI running the full gate on every change | ☐ |
| T0.6 | `ecc memory init`; record ADR-000 | ☐ |
| T0.7 | **Characterisation tests pinning current POC behaviour before any refactor** | ☐ |

**Phase 0 exit criteria:** clean clone → one command → tests pass → existing POC outputs
reproduced byte-identically.

Then **Phase 1** (eval harness + immutable baseline), and only then Phase 3 (extraction accuracy).
Full breakdown of Phases 0–8: **[.planning/v1/PLAN.md](.planning/v1/PLAN.md)**

### The gate sequence — applies to every task, no exceptions

```
G1 SPEC      task cites its REQ-IDs                        no REQ, no code
G2 RED       a failing test exists, failure captured        tdd-guide
G3 GREEN     minimum implementation passes                  tdd-guide
G4 REVIEW    reviewed by an agent that did NOT write it     code-reviewer,
                                                            python-reviewer,
                                                            silent-failure-hunter
G5 VERIFY    lint + types + tests + eval, no regression     verification-loop,
                                                            eval-harness,
                                                            delivery-gate
```

---

## 8. Blocking inputs still needed

| # | Item | Blocks |
|---|---|---|
| **OI-1** | Complete drawing set for ONE product (parent + children + PCB + manufacturing) — *partially available* | UC-02 real validation, Phase 4 |
| **OI-3** | Official controlled Word/Excel/PPTX templates | Phase 7 export |
| **OI-4** | Authoritative customer SC/CC definition document | Rule correctness |
| OI-2 | Deployment host spec (OS, cores, RAM, GPU) | Phase 7 |
| OI-5 | Internal package registry / offline wheelhouse for air-gapped install | Phase 7 |
| OI-6 | Approval to replace Tesseract with a stronger offline OCR engine | Phase 3 accuracy targets |

---

## 9. Quick reference

```powershell
# activate
.\.venv\Scripts\Activate.ps1

# run the POC
python scripts/poc_extract.py
python scripts/extract_layout_drawings.py --input-dir "data/training data" --glob "15007E_*.pdf" --dpi 150

# tests
python -m pytest tests -q

# ECC
ecc welcome
ecc catalog profiles
ecc memory init --scope project
ecc doctor

# proxy (corporate network only)
$p = [System.Net.WebRequest]::GetSystemWebProxy().GetProxy([Uri]"https://github.com").AbsoluteUri
$env:HTTP_PROXY = $p; $env:HTTPS_PROXY = $p
```
