# Decision Log — Ingenious Blueprint v1

Immutable record. Append only. Supersede by adding a new entry, never by editing an old one.

| # | Date | Decision | Rationale | Status |
|---|---|---|---|---|
| D-001 | 2026-09-15 | v1 scope = Product Memory Map + robust extraction + web UI. 3D/CAD/simulation deferred to v2. | User decision. Keeps v1 shippable; 3D is a separate, larger engineering effort with higher risk. | Accepted |
| D-002 | 2026-09-15 | Stack = FastAPI backend + Next.js/TypeScript/Tailwind/shadcn-ui frontend. | User decision. Industrial-grade, dense-UI capable, strong ecosystem for deep-zoom and graph canvases. | Accepted |
| D-003 | 2026-09-15 | **Air-gapped by default. Zero outbound network calls in the default configuration.** | User decision. Source drawings are proprietary Hella / Suzuki / NSK / TATA IP. Also the primary competitive moat — all 8 identified competitors are cloud-only. | Accepted |
| D-004 | 2026-09-15 | Higgsfield is permitted **only** via an opt-in `HiggsfieldRenderer` adapter behind the `VisualizationProvider` port: sanitised non-IP assets only, per-render human approval, logged, disabled in air-gapped builds, marketing/concept output only, never engineering evidence. | Resolves the direct conflict between D-003 and the request to use Higgsfield. Higgsfield generates pixels, not B-Rep solids — it cannot hold dimensional accuracy and cannot feed FEA, so engineering use would be unsound regardless of the network question. | Accepted |
| D-005 | 2026-09-15 | Methodology = GSD (spec → plan → tasks → TDD → fresh-context review → verify → remember), executed through ECC agents, skills and hooks. | User decision; directly serves the "get it right the first time" requirement. | Accepted |
| D-006 | 2026-09-15 | The eval harness and its immutable baseline (Phase 1) are built **before** any extraction improvement (Phase 3). | Accuracy claims without a baseline are unfalsifiable. This is the single largest cause of "multiple tries" in extraction projects. | Accepted |
| D-007 | 2026-09-15 | Phase 0 blocks all other work until the repo runs from a clean clone. | Verified 2026-09-15: no venv, dependencies absent under Python 3.13, hardcoded `C:\Program Files\Tesseract-OCR\tesseract.exe`, and execution logs referencing a different machine's user profile. | Accepted |
| D-008 | 2026-09-15 | Domain layer (`blueprint-domain`) has zero I/O dependencies; rules are testable without a PDF. | Enables 100% branch coverage on rule logic and fast, deterministic tests. | Accepted |
| D-009 | 2026-09-15 | An extracted value that cannot produce a bounding box and a source crop is not a valid value. Evidence is structural, not optional. | IATF 16949 auditability, and the explicit rejection of the "no manual review" positioning taken by competitor Draft AI. | Accepted |
| D-010 | 2026-09-15 | `not_evaluable` is a first-class rule outcome and must never be reported as `pass`. | Already correct in the POC (`LAY-STD-001`, `IBS_Global_TATA_M6`); preserved as a hard invariant and enforced by `silent-failure-hunter` review. | Accepted |
| D-011 | 2026-09-15 | Sample data: only a partial product tree is currently available. UC-02 validated against synthetic fixtures until real data arrives. | User answer to OI-1. Recorded so the limitation is never mistaken for validated capability. | Accepted |
| D-012 | 2026-09-15 | OCR engine choice (Tesseract vs PaddleOCR / Surya / docTR) is **open** and deferred to Phase 3, to be decided by measured accuracy on the Phase 1 baseline. | Avoids an irreversible engine commitment made on assumption rather than evidence. | Open — needs OI-6 |
| D-013 | 2026-09-15 | Proprietary drawing data (`data/`, `exports/`, ~164 MB of Hella / Suzuki / NSK / TATA material) committed to a **private** GitHub repository `inammi1/Ingenious-Blueprint`. | Repository owner instructed "push everything" and explicitly accepted the IP risk after being advised against it. The advice given was: exclude `data/` and `exports/`, and transfer them by USB or another private channel. Recorded here because git history is effectively irreversible — the repo must never be made public, forked publicly, or have its contents uploaded to any cloud AI service. | Accepted under owner's explicit risk acceptance |

## Superseded

_None._
