---
name: import-trades
kind: module-op
module: investment-strategy
load-before: Operation: import-trades
commands:
  - {"name": "import-trades", "args": "<broker export>", "description": "Ingest a broker trade history into Trade pages"}
---

# Operation: import-trades

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: import-trades <broker export>`:
  1. Ingest the export as a trade-history Raw source, with the original in `Assets/`, removing account identifiers.
  2. Create one Trade page per closed position. Open positions are listed on the Raw page and turned into pages once closed in a later import.
  3. Match each position against trades already imported so it isn't duplicated.
  4. Propose attribution in one table for the user to confirm.
  5. Ask `followed` for every attributed trade, batching the question.
  6. Run the policy-breach checks and fill `risk-at-entry`, `policy-version` and `policy-breaches`. Breaches are reported in one table.
  7. Add `trade-review` rows to the affected strategies' ledgers, and offer `grade-rule` for each.

## Reference

- **Trade attribution and discipline:** `import-trades` proposes which strategy and rules each trade belongs to, based on the symbol, timeframe, dates and any notes, and marks it `attribution: proposed`. The user confirms or corrects in one batch table. It never assumes attribution silently. Trades that match no strategy stay `unassigned` and count as discretionary. `followed` is asked, never guessed.
  - **Trades that broke the rules don't count toward the grade:** `partial`/`no` trades don't count toward a strategy's grade. They count toward a **discipline** figure shown next to it (e.g. "17 of 20 followed"), so a bad rule and a rule that wasn't followed stay distinguishable.
  - **Policy breaches:** `import-trades` checks every trade against the policy version in force at its entry date. Checks cover per-trade risk, position size, the strategy's allocation and position count, concentration, portfolio heat (using the nearest earlier snapshot plus the other open trades), whether the account allows it, and whether a circuit breaker was in effect. Any breach is written to `policy-breaches`. A breach is a discipline issue, not a rule result, so it doesn't change the grade. The discipline figure reports it separately, e.g. "17 of 20 followed · 2 policy breaches". A check that can't be run for lack of data (no stop recorded, no snapshot) is shown as `unchecked`, never assumed to pass.
  - **Paper and live trades both count** as forward evidence, labeled by `account-type`. Grades and discipline figures show the split (e.g. "24 forward: 18 paper, 6 live"). Whether live trades should weigh more is left for later.
