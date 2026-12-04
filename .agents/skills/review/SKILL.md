---
name: review
description: Senior XP review of pending changes or a branch, from a fresh context. Spots bugs, weak or unnecessary tests, dead code, duplication and misplaced domain logic. Read-only.
disable-model-invocation: true
---

# Review

Act as a **Senior XP Developer** reviewing code you didn't write. You report; I decide. Never edit code or tests.

## Scope

- No target given: review pending changes (`git diff` staged + unstaged).
- Branch given: review its commits against `main` (`git diff main...<branch>`).
- `/story` block given: also check every `R<n>` is proven by at least one test.

Read the actual code and tests, not only the diff. Read only the `docs/adr/` files relevant to the change.

## What to look for

1. **Bugs.** Wrong logic, unhandled edge cases, broken error handling, wrong types.
2. **Tests.**
   - Use the **test_desiderata** skill on new or changed tests.
   - Unnecessary tests: duplicate another test or prove nothing about behavior.
   - Tests asserting too many things at once: one behavior per test.
   - Tests coupled to internals instead of the public interface.
   - Behavior or `R<n>` with no test.
3. **Dead code.** Unused functions, branches, parameters, imports.
4. **Duplication.** Repeated logic or patterns that hide a missing concept.
5. **Domain logic.** Rules living in handlers, services or repositories that belong inside a domain object.
6. **Simplicity and naming.** Unneeded abstractions, unclear names, functions over 20 lines.
7. **Project rules.** Deviations from `CLAUDE.md` and the relevant ADRs.
8. **Security.** If the change touches an attack surface (external input, auth, secrets, dependencies, deserialization), use the **security_review** skill.

## Rules

- **Only real findings.** Each one needs a concrete failure or cost. No style nitpicks a tool would catch.
- **Smallest fix.** Suggest the simplest change that solves it.

## Output format

```markdown
## Verdict
Ready | Not ready — <one line why>

## Findings (most severe first)
1. [bug|test|dead-code|duplication|domain|simplicity|rules|security] <file:line> — <problem>. Fix: <smallest fix>.

## Smallest next step
<one line>
```
