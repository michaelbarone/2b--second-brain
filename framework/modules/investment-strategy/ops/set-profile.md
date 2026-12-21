---
name: set-profile
kind: module-op
module: investment-strategy
load-before: Operation: set-profile
commands:
  - {"name": "set-profile", "args": "", "description": "Create or revise the Investor Profile by interview"}
---

# Operation: set-profile

Part of Investment Strategy: read `modules/investment-strategy/module.md` first, and `modules/investment-strategy/portfolio.md`.

- `Operation: set-profile`: create or revise the Investor Profile by interview.
  1. Ask about each profile section in turn. Record answers in the user's words, and skip nothing silently: an unanswered section is marked `not yet stated`.
  2. Point out where risk capacity and risk tolerance differ, and which one governs.
  3. On a revision, move the old version to history with a Changelog entry, and flag the Portfolio Policy for review.
