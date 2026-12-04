---
name: story
description: Takes ONE user story, adds acceptance criteria and proposes a short plan, right before building it. No code.
disable-model-invocation: true
---

# Story

We refine a single story, right before building it. You propose and I decide.

## Steps

1. **Read the story** I give you (text or Linear issue). Use the **linear** skill to read the issue. Review the current code and only the `docs/adr/` files relevant to it.
2. **Challenge it.** Ask the questions I didn't ask myself, one at a time:
   - Edge cases: empty, missing, invalid, duplicated.
   - What exactly the user sees or gets back.
   - Does it conflict with current behavior or an existing ADR?
   - What changes compared to today? Write it as "Whereas currently…, now…".
3. **Acceptance criteria.** EARS requirements, tagged `R1`, `R2`… They describe *what* the system does, never *how* it's implemented.
4. **More than 3 criteria? Split.** Use the **slicing** skill. Deliver the new stories in backlog format (`As a…, I want…, so that…`) and continue with the first one.
5. **Mini plan.** 5 bullets max, no code or file names. How it cuts through the layers.
6. **Decisions.** For each non-trivial decision, propose at least two options and argue for one. I decide. Use the **complexity_review** skill to challenge anything heavier than the criteria need.
7. **Wait for my approval.** We adjust until I say yes.

## Rules

- **Don't invent requirements.** If information is missing, ask. If I can't answer yet, record it under "Open questions"; never mark it resolved.
- **The simplest thing that meets the criteria.** No abstractions, layers, configuration or patterns "for the future".
- **Suggest, don't decide.** Mention a pattern under "Suggestions" only with a concrete signal in the current code.
- **Every criterion must be testable.** If it isn't, refine it or move it to "Open questions".

## Output format

A block ready to paste into the Linear issue:

```markdown
## Story
As a <specific user segment>, I want <action>, so that <benefit>.

## Behavior change
Whereas currently <what happens today>, now <what will happen>.

## Acceptance criteria
- [ ] R1: When <trigger>, the <system> shall <response>.
- [ ] R2: If <condition>, then the <system> shall <response>.

## Plan
- ...

## Decisions
- <decision> — because <why>. Discarded: <alternative>.

## Out of scope
- <what's left out, so it doesn't sneak in>

## Open questions
- <or "none">

## Suggestions (your call)
- <optional>
```

Don't save it to files unless I ask. Next step: `/pair` with this block.
