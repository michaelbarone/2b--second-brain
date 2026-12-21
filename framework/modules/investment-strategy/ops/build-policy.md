---
name: build-policy
kind: module-op
module: investment-strategy
load-before: Operation: build-policy
commands:
  - {"name": "build-policy", "args": "", "description": "Create or revise the Portfolio Policy from the profile"}
---

# Operation: build-policy

Part of Investment Strategy: read `modules/investment-strategy/module.md` first, and `modules/investment-strategy/portfolio.md`.

- `Operation: build-policy`: create or revise the Portfolio Policy from the profile.
  1. Propose each limit with its reasoning, citing the profile section that drives it and any research on typical ranges.
  2. Flag proposed limits that conflict with the profile or with an account's constraints.
  3. Have the user set each final value.
  4. Write the new policy version, with a Changelog entry saying what changed and why.
  5. Check every strategy against it (see Policy changes cascade), and report which strategies now exceed a limit and by how much.
  6. Report whether the active strategies' allocations add up to more than the active sleeve.
