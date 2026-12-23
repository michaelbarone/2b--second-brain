---
name: work-setup
kind: module-op
module: professional-base
load-before: Operation: work-setup
commands:
  - {"name": "work-setup", "args": "[step]", "description": "Guided first setup of a work vault: you, sources, people, roles, meetings and the daily schedule"}
---

# Operation: work-setup [step]

Part of Professional Base: read `modules/professional-base/module.md` first.

The guided first setup for a work vault, offered by `init-vault` as the Work / Professional recipe's first step (`core/catalog.md`). It runs only the steps for the options in `work-options` (`## Vault config`; missing means every option the enabled modules support), in this order, so the vault is usable the same day. Every step can be skipped and comes back next time; nothing is written without the user's yes. When it runs, it stands in for the separate first-step offers in each professional module's "When enabled" line.

**Progress** is kept in `Work/Setup.md`: one line per step with its status (done, skipped, to do) and what it set, plus the date. Read it first: `work-setup` again resumes at the first step not done, and `work-setup <step>` runs one step. When every step is done or skipped, say so and offer to keep the page or delete it.

## Steps

1. **You and your organization** (always): your own contact page (`self: true`, identifiers, timezone, working hours), then the organization's internal email domains, timezone, working hours and holidays (`Operation: config professional-base`). Values the company publishes can come from a registered reference instead.
2. **Sources** (always): the tools the ticked options read, each registered once and checked with one read-only call (`core/ops/sources.md`): the calendar and transcript or notes tools (`meetings`, `one-on-ones`), chat and the reminders source (`follow-ups`), the work tracker (when a series will want the work review). Then company references: the ladder and rubric (`one-on-ones`), role or position documents. Each is added on the user's yes.
3. **People** (`one-on-ones`): your manager and your reports, one batch, each through `person-add` with two-way links; `timeline: true` on each report's page for People Management. Skip-level and matrix relationships if the user names any.
4. **Roles** (`one-on-ones`): `Operation: role` with the example roles offered (`roles.py examples`), or blank; then each person's roles on their page.
5. **Meetings** (`meetings`, `one-on-ones`): read the next two weeks of the calendar and propose the recurring series in one batch, grouped by type (1:1s only with `one-on-ones`; standing groups, project meetings and ceremonies only with `meetings`), each with its record platform and location, who leads it, and for 1:1s the user leads whether to keep focus responsibilities. Add the picked ones with `meeting-series add`; per series, offer the work review (with a tracker registered) and post-meeting messages, both off unless the user wants them.
6. **Daily rhythm** (always): propose the schedule in one batch: `prep-meetings` each working morning, `sync-meetings` and `update-tracker` during the day (`follow-ups`), `person-review` monthly (`Operation: schedule add`), and show the exact command for the user's scheduler (`core/ops/schedule.md`). Command adapters were proposed on by the recipe; if they're on, list the few commands worth knowing first (`/2b-prep-meetings`, `/2b-wrap-meetings`, `/2b-tracker`).
7. **Check** (always): `Operation: health`, then a dry run of the next working day's prep (`prep-meetings` for that date, no writes) so the user sees what they'll get. Problems found are offered as fixes, one at a time.

Log one line in `Wiki/Log.md` per run (`work-setup: <steps done>`), and report in the Chat output layout with what's left.
