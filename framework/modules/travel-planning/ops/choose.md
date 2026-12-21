---
name: choose
kind: module-op
module: travel-planning
load-before: Operation: choose
commands:
  - {"name": "choose", "args": "<trip> <decision>", "description": "Decide between a trip's options and record the winner"}
---

# Operation: choose

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: choose <trip> <decision>`: the lightweight comparison above. Sets the winner to `chosen` and the others to `dropped` (kept, so the decision can be revisited).
