---
name: grade-rule
kind: module-op
module: investment-strategy
load-before: Operation: grade-rule
commands:
  - {"name": "grade-rule", "args": "<strategy | rule | all>", "description": "Grade strategies from the trade ledger and check forward results against backtests"}
---

# Operation: grade-rule

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: grade-rule <strategy | rule | all>`:
  1. Compute each asset class's grade and evidence level from the ledger, per Grading Policy. A rule argument grades every strategy that pins it.
  2. Compare forward results against backtest results for drift.
  3. Write the grade into `grades`/`evidence-level` and a dated `## Grade history` entry.
  4. Propose any status change (promotion, probation, invalidation) with the numbers behind it, for the user to confirm. A confirmed change adds a Changelog entry.

## Reference

- **Grading (per strategy version, per asset class, per `Investing/Grading Policy.md`):**
  - **Metrics:** taken from the imported backtest report, or computed from its imported trade list with the method stated. Covers: number of trades, win rate, average win and average loss, expectancy per trade after costs, profit factor, maximum drawdown, net return against the buy-and-hold benchmark, and time in the market. Forward metrics are computed the same way from Trade pages where `followed: yes`.
  - **Two parts, always shown together:** a **performance grade** (`A`–`F`) and an **evidence level** (`none` / `in-sample` / `out-of-sample` / `forward`), e.g. "B · out-of-sample, 64 trades". Below the policy's minimum sample, the grade reads `insufficient-sample`, never a letter.
  - **Starting defaults (editable on the policy page):**
    - A letter grade needs at least 30 trades per asset class. **Long-term strategies** that trade rarely use a minimum **period** instead: by default a backtest of 10+ years that includes at least one bear market. They're graded mainly on return and maximum drawdown against their benchmark. Forward evidence comes from snapshot history rather than trade count.
    - Performance grade by profit factor after costs: A ≥ 1.75, B ≥ 1.4, C ≥ 1.15, D ≥ 1.0, F < 1.0 or expectancy ≤ 0.
    - A maximum drawdown worse than the benchmark's lowers the grade one letter.
    - **Promotion gate to `active`:** a C or better on both in-sample and out-of-sample backtests, then at least 20 forward trades with positive expectancy.
    - **Drift trigger for `probation`:** after 20+ forward trades, forward expectancy below half the out-of-sample expectancy, or a forward profit factor below 1.0.
  - **Weaker evidence:** a backtest with unresolved bias flags counts as weaker evidence. It's shown with its flags, and it can't be the only backtest behind a promotion.
