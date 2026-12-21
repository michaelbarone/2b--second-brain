---
name: build-itinerary
kind: module-op
module: travel-planning
load-before: Operation: build-itinerary
commands:
  - {"name": "build-itinerary", "args": "<trip>", "description": "Rebuild a trip's itinerary from its items"}
---

# Operation: build-itinerary

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: build-itinerary <trip>`: rebuild the itinerary in its chosen form from the trip's items. Run automatically by `add-booking` and `choose`; can be run directly after hand edits.

## Reference

- **Itinerary, generated from items:** the dated `chosen` and `booked` items are the single source of truth. The itinerary is built from them by `build-itinerary` and rebuilt whenever they change, inside a marked generated block, so the user's own notes outside that block are never overwritten.
  - **Form asked, sized by length:** `plan-trip` asks whether the user wants a per-day itinerary or one combined itinerary, suggesting combined for about four days or fewer and per-day for longer trips. The choice can be changed later; switching only rebuilds the view, since the items don't change.
  - `combined`: an itinerary section on the trip page, grouped by day.
  - `per-day`: one page per day in `Days/` (`<trip> - Day 03 - 2026-11-05`, frontmatter `type: trip-day`, `trip`, `date`, `overnight` Place link), each with a generated block and a free notes section.
  - Within a day, timed items are listed in local time, with the time zone shown when it changes; untimed items are grouped by `day-part`. Items still at `option` never appear; days with no plan show as open.
