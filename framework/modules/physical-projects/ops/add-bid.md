---
name: add-bid
kind: module-op
module: physical-projects
load-before: Operation: add-bid
commands:
  - {"name": "add-bid", "args": "<project> <quote>", "description": "Add a vendor bid from a pasted quote, email or PDF"}
---

# Operation: add-bid

Part of Physical Projects: read `modules/physical-projects/module.md` first.

- `Operation: add-bid <project> <quote>`: add a bid row from a pasted quote, email or PDF, saving the original in `Assets/`. Fields the quote doesn't state are left blank, never guessed.
