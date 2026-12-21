---
name: trip-brief
kind: module-op
module: travel-planning
load-before: Operation: trip-brief
commands:
  - {"name": "trip-brief", "args": "<trip>", "description": "Write the final trip brief with every booking and key detail"}
---

# Operation: trip-brief

Part of Travel Planning: read `modules/travel-planning/module.md` first and, for an international trip, the International trips section of `modules/travel-planning/ops/check-trip.md`.

- `Operation: trip-brief <trip>`: write the final itinerary and trip details to `<trip> Brief.md` in the trip folder: party, itinerary, every booking with its reference, times and address, cancel-by dates, key contacts, and for international trips the emergency number and embassy contact for each country. Rewritten on each run, with the date it was built. Readable offline; packaging it for sharing (e.g. PDF) is not part of this version.
