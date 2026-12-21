---
name: check-local
kind: module-op
module: physical-projects
load-before: Operation: check-local
commands:
  - {"name": "check-local", "args": "<project>", "description": "Research a project's local checks, such as permits and rules, with sources"}
---

# Operation: check-local

Part of Physical Projects: read `modules/physical-projects/module.md` first.

- `Operation: check-local <project>`: research the project's local checks (see Local checks) and record each answer with its source and checked date.
