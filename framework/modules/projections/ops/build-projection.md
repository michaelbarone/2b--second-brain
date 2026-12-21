---
name: build-projection
kind: module-op
module: projections
load-before: Operation: build-projection
commands:
  - {"name": "build-projection", "args": "<subject> [profile] [preset] [horizon] [increment] [period-start]", "description": "Build a financial or outcome projection for a subject"}
---

# Operation: build-projection

Part of Projections: read `modules/projections/module.md` first.

- `Operation: build-projection <subject> [profile] [preset] [horizon] [increment] [period-start]` — (1) resolve parameters, applying defaults and stating them back; if no `preset` is named and one plausibly fits, suggest it rather than silently applying it; (2) gather assumptions from existing vault material linked to `subject` (the profile says where; `generic` searches pages linking to `subject` and Raw sources tagged for it), pre-loading the preset's line items if chosen; (3) lay out the skeleton and label every assumption's confidence; (4) raise issues for every `missing`/`weak`/`conflict` assumption and run the sensitivity check; (5) compute the period grid and summary outputs per scenario; (6) write the `Projections/` page (revision 1) and the workbook; (7) report the summary outputs, the confidence tally, and open issues ranked by impact — framed as the specific questions whose answers would most change the projection.
