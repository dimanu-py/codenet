---
name: adr
description: Turns a decision or pattern from finished work into a new or updated ADR in docs/adr/. Never writes code or tests.
disable-model-invocation: true
---

# ADR

Capture decisions worth keeping for future work. You propose; I approve.

## Steps

1. **Find candidates.** Read what I point you to (the `/story` "Decisions" section, `docs/progress/current.md` notes, the branch diff). Propose only decisions that apply beyond this story: patterns, testing conventions, error handling, settled debates.
2. **Check what exists.** Read `docs/adr/index.md`, then the ADRs in the matching area folder. If one already covers it, extend it instead of creating a new one. If the new decision contradicts one, set the old ADR's Status to Superseded with a link to the new one, and link back from the new one.
3. **Draft.** Copy `docs/adr/adr-guidelines.md` into `docs/adr/<area>/<nnn>_<name>.md`. Numbering restarts per area. Create a new area folder only if none fits.
4. **Wait for my approval** before saving.

## Rules

- **Generalize past the origin.** Decision and Rationale state the general rule in active voice ("We will…"), not a case study of the class or feature where it was found.
- **One decision per file.** No bundling.
- **Include Good/Bad examples** when the decision is a code convention. Skip them for tooling or infrastructure.
- **Few and valuable.** If nothing is worth an ADR, say "no new ADR".
- Never edit code, tests or anything outside `docs/adr/`.
