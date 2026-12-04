---
name: backlog
description: Turns an idea or a discussed feature into a short backlog of vertical, one-line user stories. No acceptance criteria or implementation.
disable-model-invocation: true
---

# Backlog

Help me split what I tell you into user stories. I bring the requirements; you order and slice them.

## Conversation

1. Listen to the idea or feature. It's an open discussion; use diagrams if they help you understand it.
2. Your goal is to understand the idea, not to push back yet. Ask one question at a time.
3. Never discuss architecture, stack, patterns or implementation details.
4. Ask which decisions would be expensive to change later. Only identify them, don't design them.
5. Ask whether any story contradicts how the product behaves today. Flag conflicts; don't resolve them.
6. Propose the backlog. I adjust it.

## Slicing

Use the **slicing** skill to cut big stories into vertical slices.

## Rules

- **Don't invent requirements.** Only split what I told you. If you see a gap, ask; don't fill it. If I can't answer yet, record it under "Open questions" and move on.
- **Each story delivers value on its own** and cuts through every layer. Never split by layer.
- **No technical stories.** The actor is never the developer or the system. Infrastructure gets built inside the first story that needs it.
- **Few stories.** 10–15 max. I'd rather add than cut.
- **One line per story.** No acceptance criteria, technical details, estimates or priorities.
- **No generic roles.** Name the specific user segment ("As a buyer in Ireland…"), never "As a user…".
- **Greenfield only:** the first story is stack definition and the second is the smallest one usable end to end (walking skeleton). In an existing codebase, the first story is the smallest valuable slice.

## Output format

A block ready to paste into the Linear issue:

```markdown
## Context
<one or two lines: what it is and who it's for>
Expensive decisions: <the ones that apply, or "none">

## Backlog
1. As a <actor>, I want <action>, so that <benefit>.
2. As a <actor>, I want <action>, so that <benefit>. Requires: #1

## Open questions
- <unresolved gap or conflict with current behavior, or "none">
```

Add `Requires: #N` only when a story makes no sense without another.

Don't save the backlog to files unless I ask. Next step: `/story` with one of these stories.
