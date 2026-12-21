---
name: plan-epics
kind: module-op
module: product-requirements
load-before: Operation: plan-epics
commands:
  - {"name": "plan-epics", "args": "<prd>", "description": "Draft the epics and tasks that deliver a PRD"}
---

# Operation: plan-epics

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **`Operation: plan-epics <prd>`** (needs `1.0` or later; offers `baseline` first)
  1. Draft the backbone (the activities a user goes through) and the epics under it.
  2. For each, check the project's existing epics first: pin an existing one when the work is the same, split one when only part is, otherwise create a new epic. Link related epics from other projects as prior related work.
  3. Write the Approach and tasks in the order above, each task page with its `## Agent instructions` naming the hub's `repo` (if the hub has none, offer `prd-repo` from `## Vault config`, or ask when that's `none`).
  4. Check coverage both ways:
     - forward: every active Must has at least one task, and Shoulds and Coulds are reported;
     - backward: every epic and task traces to a requirement or is marked `standalone`. A task tracing to nothing is possible scope creep.
  5. Check balance: Musts over about 60% of the estimated effort is a warning.

  Re-running it after a MINOR plans only what's new or uncovered.
