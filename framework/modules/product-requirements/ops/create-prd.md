---
name: create-prd
kind: module-op
module: product-requirements
load-before: Operation: create-prd
commands:
  - {"name": "create-prd", "args": "<subject> [project]", "description": "Create a PRD from what the vault already knows"}
---

# Operation: create-prd

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **`Operation: create-prd <subject> [project]`**
  1. Find or create the project hub; ask for the project and confirm the key when it's a new one.
  2. Gather from the vault as above, and list any earlier projects' related epics, decisions and spikes as prior related work.
  3. Write the PRD as `0.1`, labelling every requirement's confidence and turning gaps into open questions.
  4. Suggest Musts, Shoulds and Coulds, and list what looks out of scope as candidate no-gos for the user to confirm.
  5. Report the status line and the open questions ranked by impact.
