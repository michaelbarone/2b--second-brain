---
name: update-prd
kind: module-op
module: product-requirements
load-before: Operation: update-prd
commands:
  - {"name": "update-prd", "args": "<prd> [change | source | baseline]", "description": "Change a PRD with cited evidence and a version bump"}
---

# Operation: update-prd

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **`Operation: update-prd <prd> [change | source | baseline]`**
  1. **Evidence gate:** the change cites its trigger (a source, decision, spike verdict, projection revision, answered question, audit finding, or a dated user statement); with none, ask.
  2. Classify it as a requirement change or a delivery change. A delivery change goes to the epic or project and doesn't touch the PRD's version.
  3. Propose MINOR or MAJOR from the table above and say why; the user confirms.
  4. Apply it, keeping IDs stable and removed rows in place, and append the version log.
  5. On MAJOR, snapshot the outgoing version and run the epic pass, showing each `needs-review` epic's changed requirements.

  `baseline` moves a draft to `1.0` after checking that every Must has acceptance criteria.
