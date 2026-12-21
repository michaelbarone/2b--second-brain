---
name: add-indicator
kind: module-op
module: investment-strategy
load-before: Operation: add-indicator
commands:
  - {"name": "add-indicator", "args": "<name> [script or link]", "description": "Create or version an Indicator page"}
---

# Operation: add-indicator

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: add-indicator <name> [script or link]`: create or version an Indicator page. Fill the build sections from the vault's Concept pages and sources, and link the Concept (create a stub if none exists). For a custom script, record its inputs and outputs, ask whether it repaints (or mark `unknown`), and set `script`. Link it to the conditions that use it. A new indicator version flags the dependent conditions, rules and strategies (see Changes cascade).
