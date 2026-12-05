---
name: add-expense
kind: module-op
module: travel-planning
load-before: Operation: add-expense
---

# Operation: add-expense

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: add-expense <trip> <amount> <what>`: add a line to the trip's Spending table (date, category, amount, note), updating `actual-total`.
