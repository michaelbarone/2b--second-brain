---
name: redate
kind: module-op
module: physical-projects
load-before: Operation: redate
commands:
  - {"name": "redate", "args": "<project> <new anchor date>", "description": "Move a project's offset-dated lines to a new anchor date"}
---

# Operation: redate

Part of Physical Projects: read `modules/physical-projects/module.md` first.

- `Operation: redate <project> <new anchor date>`: move every open offset-dated line to match a new anchor date.
