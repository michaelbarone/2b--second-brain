---
name: import-holdings
kind: module-op
module: investment-strategy
load-before: Operation: import-holdings
---

# Operation: import-holdings

Part of Investment Strategy: read `modules/investment-strategy/module.md` first, and `modules/investment-strategy/portfolio.md`.

- `Operation: import-holdings <export>`: create a Portfolio Snapshot from a position and balance export, with the original in `Assets/` and account identifiers removed. Then run `check-portfolio` against it.
