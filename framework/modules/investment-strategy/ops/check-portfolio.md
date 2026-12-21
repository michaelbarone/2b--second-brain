---
name: check-portfolio
kind: module-op
module: investment-strategy
load-before: Operation: check-portfolio
commands:
  - {"name": "check-portfolio", "args": "[snapshot]", "description": "Check a portfolio snapshot against the policy in force"}
---

# Operation: check-portfolio

Part of Investment Strategy: read `modules/investment-strategy/module.md` first, and `modules/investment-strategy/portfolio.md`.

- `Operation: check-portfolio [snapshot]`: check the latest (or named) snapshot against the policy in force. It checks allocation against target and the rebalancing bands, portfolio heat, concentration, cash reserve and custody. It also reports the drawdown from the peak snapshot value and which circuit-breaker stage applies, if any, plus years remaining against the glide-path bands. Reports each breach or rebalancing need with the numbers behind it. A newly reached circuit-breaker stage is reported first and added to the Portfolio Policy's `## Status log`. It stays in effect until the user confirms the review the policy calls for. Proposes actions (e.g. rebalance, reduce sizing, pause) for the user to decide on. Never assumes they've been done.
