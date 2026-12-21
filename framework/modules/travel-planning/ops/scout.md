---
name: scout
kind: module-op
module: travel-planning
load-before: Operation: scout
commands:
  - {"name": "scout", "args": "<place | criteria>", "description": "Research a destination, or find destinations matching criteria"}
---

# Operation: scout

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: scout <place | criteria>`: research a destination, or find destinations matching criteria (e.g. "4-day trip within 6 hours' drive, good for a 7-year-old, in November"). Creates or updates Place pages with highlights, best seasons, getting there, typical costs and things to know, each with sources and a checked date. For a place in another country, also builds or refreshes that country's check. With criteria, returns a shortlist; when run for a trip, links the results to it.
