---
name: ingest-backtest
kind: module-op
module: investment-strategy
load-before: Operation: ingest-backtest
commands:
  - {"name": "ingest-backtest", "args": "<report file> [strategy]", "description": "Ingest a backtest report, pinning the strategy, rule and indicator versions"}
---

# Operation: ingest-backtest

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: ingest-backtest <report file> [strategy]`:
  1. Keep the original export in `Assets/`.
  2. Create the Backtest page, pinning the strategy, rule and indicator versions. Anything the report doesn't make clear is asked, never assumed.
  3. Extract or compute the metrics and the benchmark.
  4. Run the bias check.
  5. Add a `backtest` (or `comparison`) row to the evidence ledger of the strategy and each rule.
  6. Offer to run `grade-rule`.

## Reference

- **Bias check (on every imported backtest):** flags, each written to `bias-flags` and explained in `## Bias check`.
  - `repainting`: any indicator used has `repaints: yes/unknown`.
  - `no-costs`: commission or slippage not stated.
  - `survivorship`: the universe was defined as of today rather than as of the test period.
  - `look-ahead`: signals use data not available at the bar they act on.
  - `overfit-risk`: a high `optimization-runs` count on the same data, or parameters tuned on the period being reported.
  - `small-sample`: below the policy minimum.
  - `short-period`: the period covers only one market regime (e.g. only a bull market).
  - `sizing-mismatch`: the backtest's position sizing differs from the strategy's `risk-per-trade` under the current policy, so its drawdown and return figures don't reflect how the strategy would actually be run. Returns scale with sizing. Drawdown doesn't scale in a straight line, so it isn't adjusted, only flagged.
  - `option-pricing`: option results come from modeled prices (from the underlying or a pricing model) rather than historical option quotes, or assume fills at the mid price with no bid-ask cost. Option backtests without quoted prices are common; the flag makes that visible.
  - A flag the report can't settle is recorded as `unknown`, never assumed clear.
