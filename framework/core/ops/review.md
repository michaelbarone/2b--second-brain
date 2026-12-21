---
name: review
kind: core-op
load-before: Operation: review
commands:
  - {"name": "review", "args": "", "description": "Sweep deadlines, stalled items, routines, the Ecosystem page and old memories"}
---

# Operation: review

Generic replacement for a periodic (daily/weekly/ad hoc) review — cadence is whatever the user runs it at.

1. Deadline sweep: pull in `Projects/`'s Deadline hook (core, always present — see `core/ops/projects.md`) plus any other active module's own `**Deadline hook:**` line (e.g. Personal CRM's) — that's the actual mechanism, not "any module-tracked due date" left to infer. Anything due within 7 days gets flagged at the top of the response and listed in `Inbox/Attention.md` (overwritten each sweep — it's a dashboard, not a log). Ecosystem renewals are core, not module-specific, and are always included regardless.
2. Summarize activity since the last review: pages created/updated, module-specific pipeline movement.
3. Check for stagnant items: Outputs/projects/routines with no update in 30+ days, flagged. Paused projects are skipped until their `resume-date`, then asked about (resume, re-date or cancel); a stalled project (not paused) gets the choice to resume, pause with a date, cut scope or cancel. Projects whose budget forecast exceeds budget plus contingency are flagged too.
4. Review `Ecosystem.md`: upcoming renewals, cost changes, unused tools or credentials to revoke.
5. Check `Routines/` for broken or stale routines. For scheduled jobs, run `schedule.py check` and `schedule.py list` (`core/ops/schedule.md`): jobs whose `last-result` is held or failed, missed runs, and pending items waiting more than 7 days.
5a. Vault memory: list memories not confirmed in over 180 days and ask whether each still holds (see `core/ops/memory.md`).
6. If the review period produced a clear new finding worth acting on, update the relevant `Outputs/` page, citing receipts.
7. Append to `Wiki/Log.md`.
