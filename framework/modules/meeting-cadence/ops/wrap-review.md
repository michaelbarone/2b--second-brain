---
name: wrap-review
kind: module-op
module: meeting-cadence
load-before: Operation: wrap-review; answering proposals from meeting wraps
commands:
  - {"name": "wrap-review", "args": "[show | approve <numbers> | dismiss <numbers> | clear]", "description": "Go through the proposals your meeting wraps left: approve, dismiss or clear them"}
---

# Operation: wrap-review [show | approve <numbers> | dismiss <numbers> | clear]

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first (Wrap Review).

Answers the proposals in `Work/Cadence/Wrap Review.md` in any chat. A plain reply such as "approve 1, 3; dismiss 2" does the same.

- **show** (default): `cadence.py review list`, shown by meeting, newest first: each number with its kind, what would change and where, and why. Stale ones are marked; ones offered for cleanup ask "dismiss or archive?".
- **approve <numbers>:** `cadence.py review decide --approve <numbers>`, then apply each returned proposal through its script: a record or goal update with `shared_doc.py next` (owned sections only), a tracker item with `tracker.py add`, a thread note with `tracker.py threads note`, a ceremony topic with `cadence.py topics`, an audience preference on the contact page, a message draft sent only on an explicit "send". Then `review decide --done <numbers>`. A proposal that can't be applied (the record changed, the section isn't owned) stays approved, and the reason is said.
- **dismiss <numbers>:** `review decide --dismiss <numbers>`.
- **archive <numbers>:** for long-stale proposals, on the user's yes: `review archive --ids <numbers>`.
- **clear:** `review clear` removes decided and cleared entries; `review clear --all --yes` empties the file, only when the user says so.

Report briefly what was applied, dismissed and still waiting.
