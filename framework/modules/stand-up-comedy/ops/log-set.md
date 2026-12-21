---
name: log-set
kind: module-op
module: stand-up-comedy
load-before: Operation: log-set
commands:
  - {"name": "log-set", "args": "<set> [date] [venue] [notes or recording link]", "description": "Log a performance with its running order and notes"}
---

# Operation: log-set

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: log-set <set> [date] [venue] [notes or recording link]`: (1) if a recording is given, transcribe it where possible into `Raw/` with the original link (see Recording transcripts); (2) create the Performance page, with the running order and version numbers snapshotted; (3) record one score per bit from what the user reports, **asking for any not given rather than guessing**. A transcript's laughter markers can be shown as context but never replace the user's score; (4) update each bit's `last-performed`, `stage-count` and `recent-scores`, and append a dated entry to its `## Stage history`; (5) if a transcript exists, compare what was said on stage against each bit's `## Current` and show the differences (ad-libbed tags, reworded punches). For those, or for changes the user reports, ask whether any should become a new `## Current` version, **in the user's own on-stage wording**; (6) suggest status changes backed by the scores (e.g. `workshopping → working`) for the user to confirm; (7) if the notes, recording or conversation suggest the set was released publicly, offer a Burn review.
