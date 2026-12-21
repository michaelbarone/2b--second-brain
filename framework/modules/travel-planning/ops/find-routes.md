---
name: find-routes
kind: module-op
module: travel-planning
load-before: Operation: find-routes
commands:
  - {"name": "find-routes", "args": "<trip> <from> <to> [date]", "description": "Compare ways to get between two places for a trip"}
---

# Operation: find-routes

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: find-routes <trip> <from> <to> [date]`: compare ways to get between two places (drive, fly, train, bus, ferry): time door to door, estimated cost for the party, and tradeoffs. Records each as a Leg with `status: option`. For long drives, proposes how to split them against the daily driving limit, with stops.

## Reference

- **Road trips:**
  - **Daily driving limit:** the user's own limit from the trip or Travel Profile wins. Without one, `plan-trip` suggests one from the party and says it's a rule of thumb, not a rule: by the youngest child's age (under 2: 3–4 hours; 3–5: 4–5; 6–10: 5–6; 11 and over: 6–8), or about 4–6 hours of driving (roughly 250–400 miles) for adults only.
  - **Stops:** a break about every two hours (more often, every 90–120 minutes, with children under 6), planned as real stops at Places along the route, with a `backup` indoor option near each.
  - **Shape:** routes are built around 2–3 anchor destinations, long drives are split into days with overnight stops, and a buffer day with no firm plans is suggested, adding about one day to the driving-hours estimate.
  - **Car seats:** each child needs the right seat for their age and size on every drive leg and rental; seat rules can vary by state or country on the route, so `check-trip` names the places to check.
  - **Distances:** from web research they're approximate and marked `estimate: true`; a maps or routing tool, when available in the session, is used instead and noted as the source.
