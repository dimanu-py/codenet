# Slicing Reference

## Vertical slicing

### What it is

A vertical slice is a piece of work that goes through **every layer** of the system and gives someone something they can use.
A horizontal slice builds one layer at a time and gives nobody anything until the last one lands.

```
            Horizontal (by layer)            Vertical (by value)

            ┌──────────────────────┐         ┌────┬────┬────┬────┐
 Interface  │      Story 3         │         │    │    │    │    │
            ├──────────────────────┤         │ S1 │ S2 │ S3 │ S4 │
 Logic      │      Story 2         │         │    │    │    │    │
            ├──────────────────────┤         │    │    │    │    │
 Data       │      Story 1         │         │    │    │    │    │
            └──────────────────────┘         └────┴────┴────┴────┘
            Value only after story 3          Value after every slice
```

### Why

- **Feedback early.** Each slice reaches a real user, so we learn if we're building the right thing before building all of it.
- **Risk early.** Every slice touches every layer, so integration problems show up in the first one, not the last.
- **Stop anytime.** If priorities change, what's done is already useful. A half-built horizontal stack is waste.
- **Small and testable.** A thin slice has a few clear outcomes, so it's easy to test and review.

### What a good slice looks like

- Someone can use it, even if it's one internal user.
- It can be demoed: "now you can …".
- It can be tested end to end.
- It ships in 1–3 days.
- It's thinner than feels comfortable: hardcoded values, manual steps and no polish are fine.

### Example

Feature: *"Sales managers get a monthly report with revenue, expenses, charts, exported as PDF and emailed."*

Horizontal split (wrong):
1. Build the reporting tables.
2. Build the calculation service.
3. Build the PDF renderer and email.

Nothing is usable until step 3.

Vertical split (right):
1. Managers see this month's revenue total as plain text. *(start with the outputs, simplify outputs)*
2. Add expenses to the same report.
3. Export it as CSV.
4. Email it monthly. *(manual first: someone could send it by hand until here)*
5. Render as PDF with charts.

Each step is usable on its own, and the team can stop after any of them.

## Hamburger Method

### What it is

A technique by Gojko Adzic for features with **no obvious split point**. The red flags in `SKILL.md` find nothing to cut ("implement notifications"),
but the feature is still too big.

The metaphor: the feature is a hamburger. The bun on top is the user; underneath are the **layers**, the steps the feature goes through.
You don't eat a hamburger one layer at a time. You take a bite through all of them. Each bite is a vertical slice.

```
   ╭──────────────────────────────────╮
   │              User                │
   ├──────────────────────────────────┤
   │  Detect price drop      1.1 ▸ 1.2 ▸ 1.3 ▸ 1.4
   │  Find watching users    2.1 ▸ 2.2 ▸ 2.3 ▸ 2.4
   │  Write message          3.1 ▸ 3.2 ▸ 3.3 ▸ 3.4
   │  Deliver                4.1 ▸ 4.2 ▸ 4.3 ▸ 4.4
   ╰──────────────────────────────────╯
         ↑ first bite takes the simplest option of each layer
```

### Why it works

Splitting usually stalls because people only picture two versions of each step, "nothing" or "the full thing". Listing **several options per layer**,
from crude to complete, reveals cheap versions that still work. The first slice combines the cheapest working option of every layer.
Later slices upgrade one layer at a time.

### Steps

1. **Layers.** Name the 3–6 functional steps of the flow, in business terms, not "frontend/backend/database".
2. **Options.** For each layer, list 3–5 options from simplest to most complete. The typical gradient is manual → scripted → automated → scalable.
3. **Filter.** Remove options that are expensive, slow to ship or hard to undo.
4. **First bite.** Pick the simplest option per layer that still works end to end.
5. **Next bites.** Each next slice upgrades one layer or widens who it reaches.

### Example

Feature: *"Notify users when a product they watch drops in price."*

| Layer                  | Options (simplest → most complete)                                                                        |
|------------------------|-----------------------------------------------------------------------------------------------------------|
| 1. Detect price drop   | 1.1 manual daily check · 1.2 scheduled job · 1.3 event on price change · 1.4 real-time stream             |
| 2. Find watching users | 2.1 one test user · 2.2 query the watchlist · 2.3 watchlist with preferences · 2.4 segmented by behaviour |
| 3. Write message       | 3.1 plain text · 3.2 simple template · 3.3 branded HTML · 3.4 personalised content                        |
| 4. Deliver             | 4.1 manual email · 4.2 scripted email · 4.3 email service · 4.4 queue with retries, multi-channel         |

- **First bite:** 1.2 + 2.2 + 3.1 + 4.3. A scheduled job finds drops, queries the real watchlist and sends a plain-text email. It's usable by real users within days.
- **Next bites:** 1.3 reacts to events instead of polling, then 3.2 adds a template, then 4.4 adds retries.

Notice the first bite isn't the crudest option everywhere. It's the cheapest combination that real users can actually use.

## Red flags or Hamburger?

| Situation                                           | Use                                                                  |
|-----------------------------------------------------|----------------------------------------------------------------------|
| The story text has "and", "or", "manage", "unless"… | Red flags + heuristics                                               |
| One clear story, but big and with no obvious seams  | Hamburger                                                            |
| Both                                                | Split by red flags first, then Hamburger on each piece still too big |
