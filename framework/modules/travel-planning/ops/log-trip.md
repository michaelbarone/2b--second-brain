---
name: log-trip
kind: module-op
module: travel-planning
load-before: Operation: log-trip
commands:
  - {"name": "log-trip", "args": "<trip>", "description": "Record how a trip went, after it"}
---

# Operation: log-trip

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: log-trip <trip>` (optional): after the trip, take in what the user provides (notes, a pasted journal, receipts, photos' captions), saving the user's own notes as a `Raw/` source (`source-type: trip-notes`), then ask a few follow-up questions: highlights, what to skip or repeat, how each place and stay was, how the party (especially kids) found it, and actual spending. Writes a Trip log section on the trip page, sets `actual-cost` where known, and updates each Place's `visited`, `rating` and visit notes, so the next trip benefits.
