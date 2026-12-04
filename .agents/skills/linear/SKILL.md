---
name: linear
description: Finds and updates Linear issues for this project, including labels, status transitions, and the sdd/not-sdd flow. Use whenever the task starts from or updates a Linear issue.
---

# Linear

Features are tracked as Linear issues in the **Instant Python Metrics** project (team: **Dimanupy**).

## Issue states

`Backlog` → `Todo` → `In Progress` → `Release` → `Done`

## Labels

- `sdd`: needs the spec conversation and human approval before code.
- `not-sdd`: the issue title and description are the contract; go straight to code.

## Finding the next issue

1. Use `linear_list_issues` with `project: "Instant Python Metrics"`.
2. Consider only `Backlog` and `Todo`, ordered by priority. Ignore `Release` and `Done`.
3. Read the chosen issue with `linear_get_issue` before doing any work.

If the issue is already `In Progress`, ask whether to resume it or start over.

## Flow

### sdd

1. `Backlog` → `Todo` with `linear_save_issue`.
2. Run the **story** skill. Stop and wait for the human to approve the criteria and plan.
3. On approval, `Todo` → `In Progress`.
4. Run the **pair** skill.
5. Run the **review** skill in a fresh session.
6. On approval, `In Progress` → `Release`.

### not-sdd

1. `Backlog` → `Todo` → `In Progress`.
2. Run the **pair** skill, using the issue title and description as the contract.
3. Run the **review** skill in a fresh session.
4. On approval, `In Progress` → `Release`.

## Status rules

- Move to `Release` only after the review approves.
- Never set `Done`; the user does that manually.
- Never change status while writing specs, coding, or reviewing unless the flow above says so.
- Do not start `sdd` work whose criteria are not approved.
- Do not start `not-sdd` work whose description is not clear enough to guide the work.

## Tools

- `linear_list_issues` — find candidate issues.
- `linear_get_issue` — read an issue and its discussion.
- `linear_save_issue` — move an issue through the states above.
