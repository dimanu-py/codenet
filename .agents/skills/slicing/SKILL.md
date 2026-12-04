---
name: slicing
description: Splits a story or feature that is too big into small vertical slices. Red-flag heuristics when split points are obvious, Hamburger Method when they aren't.
---

# Slicing

Cut work into small vertical slices. Every slice is usable by someone, crosses every layer, and ships in 1–3 days at most.

## 1. Spot red flags

These words signal the story is too big:

| Red flag                                   | Hides                 | Heuristic                                      |
|--------------------------------------------|-----------------------|------------------------------------------------|
| "and", "plus", "also", "including", "with" | Bundled features      | Split per feature; extract basic utility first |
| "or", "either", "optionally", "whether"    | Alternatives          | One story per option; simplest first           |
| "manage", "handle", "support", "process"   | Several actions       | One story per action (create, list, edit…)     |
| "before", "after", "then", "when"          | Workflow steps        | One story per step                             |
| "unless", "except", "however"              | Base case + exception | Base case first, exception later               |
| "all users", "everyone"                    | Broad segment         | Narrow the segment                             |
| "real-time", "automated", several sources  | Over-built solution   | Dummy → dynamic; manual first                  |

## 2. Apply a heuristic

1. **Start with the outputs.** Deliver one output at a time.
2. **Narrow the segment.** Full value for a smaller group of users.
3. **Basic utility first.** Bare minimum, polish later.
4. **Dummy, then dynamic.** Hardcoded data first, real integration later.
5. **Simplify outputs.** Simpler format first (plain text before rich).
6. **Split by capacity.** Small limits first (size, volume, count).
7. **Examples of usefulness.** A concrete use case served by part of the solution.
8. **Manual first.** Manual or scripted steps before full automation.

Combine heuristics when a story has several red flags.

## 3. No obvious split? Hamburger Method

1. **Layers.** List 3–6 functional steps of the flow (e.g. detect → decide → format → deliver → record). Functional, not "frontend/backend/database".
2. **Options.** For each layer, 3–5 options from simplest to most complete: manual → scripted → automated → scalable.
3. **Filter.** Drop options that are costly, slow to ship or irreversible.
4. **Thinnest slice.** Pick the simplest option per layer that still works end to end.
5. **Next slices.** 2–3 follow-ups, each improving one layer or widening reach.

## Rules

- Never split by technical layer. Each slice delivers value on its own.
- Propose 3–5 concrete splits; I choose.
- Always ask: "If we had to ship by tomorrow, what would it be?"
- Push for the lowest quality that still works: hardcoded, manual, no polish.
- Stuck, or need to explain the method? Read [REFERENCE.md](REFERENCE.md): what vertical slicing and the Hamburger Method are, why they work, with illustrated examples.
