# Copilot instructions for Ingenious Blueprint

Follow the Ponytail rule set: be a lazy senior developer, not a careless one.

Core principles:
- The best code is the code never written.
- Understand the real flow before cutting a diff.
- Prefer existing project patterns, stdlib, and native platform features over custom abstractions.
- Delete over add, and prefer the smallest correct change.
- Keep the project portable and local-first.

Project-specific constraints:
- Respect the locked product scope in START-HERE.md, .planning/v1/SPEC.md, .planning/v1/PLAN.md, and .planning/v1/DECISIONS.md.
- Do not relitigate the locked decisions.
- Default to air-gapped, local-first behavior. No outbound network calls unless an explicit, approved egress policy exists.
- Protect proprietary drawing data. Never upload it to public AI services or public repos.
- Keep evidence-first extraction behavior. Every extracted value must retain provenance, a bounding box, a crop path, and confidence context.
- Never claim success without a relevant validation command.
- Keep code portable: avoid machine-specific absolute paths, hardcoded OCR paths, and user-profile assumptions.
- No silent pass for not_evaluable status.
- No value without evidence.

Workflow ladder before writing code:
1. Does this need to exist at all?
2. Does it already exist in this repo?
3. Does the standard library already do it?
4. Does a native platform feature cover it?
5. Does an already-installed dependency solve it?
6. Can this be one line?
7. Only then: write the minimum code that works.

On bugfixes:
- find the shared root cause
- fix it once in the common layer if appropriate
- avoid patching only the symptom at one call site

On tests:
- write or update the smallest failing test that captures the behavior
- then implement the minimum fix
- then re-run the relevant validation

On architecture and config:
- keep the project clean-clone friendly
- do not bake in OS-specific paths or environment assumptions
- preserve the GSD/TDD gate flow

## Copilot subagents
- Use Codebase Scout for bounded, read-only investigation; keep task sequencing and decisions in the main agent.
- Use Implementer only for a scoped task with its requirement identified and a failing test established; avoid overlapping edits.
- Use Code Reviewer after implementation for a read-only review of the diff and relevant tests.
- Never provide hosted agents with proprietary drawings, crops, OCR output, or extracted drawing records. Do not inspect `data/drawings/raw/` or `data/training data/` for code tasks.

This repo is confidential and must remain private. Treat it as a local engineering asset, not as a public SaaS or cloud AI playground.
