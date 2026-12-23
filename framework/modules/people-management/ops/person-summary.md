---
name: person-summary
kind: module-op
module: people-management
load-before: Operation: person-summary
commands:
  - {"name": "person-summary", "args": "<person> [since]", "description": "A performance summary since the period start, from what's on record"}
---

# Operation: person-summary \<person\> \[since\]

Part of People Management: read `modules/people-management/module.md` first.

1. **Read** `people_mgmt.py summary --person <page> [--since <date>]` (default: the start of the `summary-period`), plus what it lists under `also-read`: the library's meetings involving the person (`library.py query --person <page> --since <date>`) and their open follow-ups (`tracker.py list --person <page>`, when Follow-up Tracker is enabled).
2. **Draft** in the Chat output layout, every item cited: cadence and gaps; goals and how they moved (criteria met, changed with the reason, still open); delivery and wins; concerns and patterns, citing the flags; open follow-ups. The person's own words marked "as written".
3. Company references first, else Professional Base's `guidance.md`; say which. Saved privately only on request (`Work/People/<person>/` as a dated page); never posted or sent.
