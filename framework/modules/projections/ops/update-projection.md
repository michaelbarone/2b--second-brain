---
name: update-projection
kind: module-op
module: projections
load-before: Operation: update-projection
commands:
  - {"name": "update-projection", "args": "<projection> [new details or source]", "description": "Update a projection with new details, or work its open issues"}
---

# Operation: update-projection

Part of Projections: read `modules/projections/module.md` first.

- `Operation: update-projection <projection> [new details or source]` — (0) if no new details are given, offer to work the open issues, highest impact first: `ask-user` issues are asked directly; `search-web` issues get a web search whose candidates go to an `Inbox/` shortlist (a checklist item on the projection's issues card, not a separate card) and are ingested only once the user confirms — never auto-ingested, same as core `digest`; `ingest-document` issues name the document to ask for; then continue with whatever came in; (0b) **evidence gate:** name the trigger for this revision (a newly ingested source, a dated user statement, an answered issue, or an `audit-projection` finding) — with no trigger, ask rather than revise; (1) take in the new information: a substantive new document goes through core `Operation: ingest` (or a module's meeting-ingest operation) first so its figures are citable; brief facts stated by the user are recorded as `user-stated` with today's date; (2) check every open issue against it and mark each `answered`, `resolved`, or still `open`, citing the source for any answer; (3) revise affected assumptions — the new value becomes current, the prior value stays in that assumption's history (core append-don't-overwrite), and a value conflicting with an existing `sourced` one goes through Contradiction handling rather than silently replacing it; (4) re-scan for issues the new information raises; (5) recompute the grid, summary, and workbook, setting `changed-in` on every assumption whose value changed; (6) decide whether the revision is material — if it is, snapshot the outgoing page first — then append a revision-log entry and bump `revision`/`last-updated`/`status` (and `last-material-revision`, `decision-ready` where they change); (7) report the trigger, whether the revision was material, issues closed, issues opened, before → after deltas on the summary outputs, and, for a decision-grade projection, whether it is decision-ready.
