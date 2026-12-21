---
name: define-rule
kind: module-op
module: investment-strategy
load-before: Operation: define-rule
commands:
  - {"name": "define-rule", "args": "<idea | research page | candidate page#n> [strategy]", "description": "Turn a trading idea into a testable rule built from indicator conditions"}
---

# Operation: define-rule

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- `Operation: define-rule <idea | research page | candidate page#n> [strategy]`:
  1. State the rule back in the user's words, or read the candidate row.
  2. Rewrite its trigger as indicator conditions, and confirm that wording with the user.
  3. Break the trigger into conditions. Reuse existing Condition pages where the test matches, and create new ones (`status: draft`) otherwise. Link the indicators each needs. A pattern with no indicator yet gets an Indicator page with `status: needed`, which describes the signal it must output, and the rule stays `draft`.
  4. Record the rationale with citations.
  5. Check for duplicates and conflicts with existing rules, e.g. two entry rules in the same strategy with opposite conditions, or a rule already invalidated for the same asset class. Flag a rule whose `direction` doesn't fit the strategy's.
  6. For a `sizing` or `stop` rule, check it against the Portfolio Policy's per-trade risk, position limits and the account constraints, and flag anything that could exceed them.
  7. Attach it to a strategy if one was named, which pins it in a new strategy version. The new version is checked against the policy the same way a new policy version checks strategies.
  8. For a candidate row, link the new Rule page from the row and from `## Assigned to draft strategies`, and remove it from the strategy skeleton's `## Candidate rules (to define)` (see Draft strategies).
