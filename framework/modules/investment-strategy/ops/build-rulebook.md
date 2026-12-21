---
name: build-rulebook
kind: module-op
module: investment-strategy
load-before: Operation: build-rulebook
commands:
  - {"name": "build-rulebook", "args": "<need | strategy | all>", "description": "Write a dated rulebook of the policy and strategy rules in force"}
---

# Operation: build-rulebook

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: build-rulebook <need | strategy | all>`: write a dated rulebook to `Outputs/Investment Strategy/`. It covers:
  - **The overall rules first:** a summary of the Portfolio Policy version in force. That includes allocation targets and bands, per-trade risk, position, heat and concentration limits, circuit breakers and their current stage, and the current glide-path band. Also the latest snapshot's allocation against target.
  - Each strategy's allocation, `risk-per-trade` and `max-positions` within that policy.
  - Every `active` strategy for that need: its pinned rules in their current wording, scenario table, grade and evidence level per asset class, and discipline figure.
  - Strategies on `probation`, marked as such, with the reason.
  - Strategies in `forward-testing`, listed as candidates, not best practice.
  - **What changed since the previous rulebook for the same need:** promotions, probations, invalidations and version changes, each with its reason and evidence link.
  - Earlier rulebooks are never rewritten. Each new one links back to the one before it.
