---
name: daily
kind: core-op
load-before: Operation: plan-day, close-day
commands:
  - {"name": "plan-day", "args": "", "description": "Write a short morning plan from what is due, overdue and resurfaced today"}
  - {"name": "close-day", "args": "", "description": "Log what got done today, leaving anything unfinished visible for tomorrow"}
---

# Operation: plan-day and close-day

## Operation: plan-day

A morning ritual: synthesize what's already live elsewhere into one short, readable plan — never a new data source of its own, never a board/status change.

1. Gather anything due today or overdue — same mechanism as `review`'s deadline sweep: `Projects/`'s Deadline hook (core, always present) plus any other active module's own declared one.
2. Surface today's Resurfaced items (see `core/ops/dashboard.md`), if `Dashboard.md` exists.
3. Present the combined result as a short ordered list. Does not move any card, check any box, or write anything back to vault content — read-only synthesis with respect to Projects/Wiki data.
4. Record this run's date/time in `Routines/Daily Ritual.md`'s `plan-day-last-run` field (create the page, seeded with both fields empty, on first-ever run of either this operation or `close-day`). This is bookkeeping about the ritual itself, not vault content — it doesn't relax step 3's read-only guarantee.

## Operation: close-day

An evening ritual, paired with `plan-day`: log what happened, let anything unfinished simply remain visible for tomorrow rather than requiring an explicit "carry it over" step.

1. Ask what got done today, or read it from Tasks-plugin done-dates (`✅ YYYY-MM-DD`) if that plugin and dated checklist items are in use — never infer completion silently.
2. Append a one-line summary to `Wiki/Log.md`.
3. Anything still open or overdue needs no explicit rollover — the same live queries `plan-day` and the Dashboard's needs-attention widget use will simply keep showing it tomorrow. Never mark anything done without the user confirming it actually happened, per core Boundaries.
4. Record this run's date/time in `Routines/Daily Ritual.md`'s `close-day-last-run` field (same file `plan-day` uses; create it if this is the first-ever run of either operation).

## Scheduled runs

Either operation can be a scheduled job (a `Routines/` page with `operation: plan-day` and, for example, `at: ["07:30"]`, `days: [mon, tue, wed, thu, fri]`; see `core/ops/schedule.md`). Run by the clock, with no one to show the plan to:

- **plan-day** writes the plan to `Inbox/Plan <YYYY-MM-DD>.md` (replacing that day's page if it reruns) and records its run as usual. Still read-only toward Projects and Wiki data.
- **close-day** can't ask what got done, so it queues that question as one pending item, with whatever the Tasks plugin's done-dates already show, and appends nothing to `Wiki/Log.md` until the user answers it through `Operation: pending`.
