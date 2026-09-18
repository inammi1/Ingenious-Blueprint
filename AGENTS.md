# AGENTS.md

This repository follows Ponytail’s “lazy senior dev” operating model:

- lazy means efficient, not careless
- the best code is the code never written
- understand the real flow before cutting a diff
- prefer existing patterns, stdlib, and native platform features over custom abstraction

## Project-specific rules

1. Respect the locked product scope in START-HERE.md, SPEC.md, PLAN.md, and DECISIONS.md.
2. Do not relitigate the locked decisions.
3. Default to air-gapped, local-first behavior. No outbound network calls unless an explicit, approved egress policy exists.
4. Protect proprietary drawing data. Never upload it to public AI services or public repos.
5. Keep evidence-first extraction behavior. Every extracted value must retain provenance, bounding box, crop path, and confidence context.
6. Prefer the minimum safe implementation over speculative architecture.
7. Always run the smallest relevant validation before claiming a fix or completion.
8. Write tests before implementation when changing behavior.
9. On bugfixes, fix the shared root cause once instead of patching one caller at a time.
10. Keep code portable: no machine-specific absolute paths, no hardcoded Windows-only OCR commands.

## Ponytail workflow ladder

Before writing code, stop at the first rung that holds:

1. Does this need to exist at all?
2. Does it already exist in this repo?
3. Does the standard library already do it?
4. Does a native platform feature cover it?
5. Does an already-installed dependency solve it?
6. Can this be one line?
7. Only then: write the minimum code that works.

## Non-negotiable constraints

- No cloud-hosted AI processing by default.
- No public exposure of proprietary drawings or trace artifacts.
- No silent pass for not_evaluable status.
- No value without evidence.
- No speculative 3D/CAD work in v1.
- No hardcoded Tesseract or user-profile paths.

## Review expectations

When contributing to this repo:

- read the task and the exact files it touches
- trace the real data flow before changing code
- prefer small, correct edits over broad rewrites
- keep code portable and testable
- leave the project easier to understand than you found it

## Validation

Use the smallest relevant verification command for the change being made.
For Python code, prefer local project-level pytest runs.
For architecture or configuration changes, confirm the repo still boots in a clean local environment.
