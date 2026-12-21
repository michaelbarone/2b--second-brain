---
name: review-rules
kind: module-op
module: investment-strategy
load-before: Operation: review-rules
commands:
  - {"name": "review-rules", "args": "", "description": "List strategies, grades and rules that need attention"}
---

# Operation: review-rules

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: review-rules`: lists what needs attention.
  - Strategies whose forward results are drifting from their backtests.
  - Grades that are out of date (`grade-version` behind `current-version`).
  - Rules flagged by new research since the last review.
  - `draft` rules and `needed` indicators blocking them.
  - Strategies stuck at `insufficient-sample`.
  - Trades still `unassigned` or missing `followed`.
  - Backtests with unresolved bias flags.
  - Strategies not graded in 30+ days (core staleness window).
  - Strategies on `probation` longer than the policy's review window.
  - Strategies checked against an out-of-date Portfolio Policy version, or exceeding its limits.
  - Portfolio Policy review triggers that have been reached. Covers a glide-path band crossed, a profile change, a circuit breaker waiting on its review, or the set review period passed.
  - No holdings snapshot in 30+ days, which leaves heat, drift and drawdown checks out of date.
  - Draft strategies with no candidate or rule for an entry, an exit or a stop.
  - Candidate rows with placeholders still unfixed on rules being moved to testing.
