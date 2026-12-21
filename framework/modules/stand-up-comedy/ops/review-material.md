---
name: review-material
kind: module-op
module: stand-up-comedy
load-before: Operation: review-material
commands:
  - {"name": "review-material", "args": "", "description": "List stale bits, open premises and good starting points for new work"}
---

# Operation: review-material

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: review-material`: list bits with no stage time in 30+ days (core staleness window), premises still `exploring` with no chosen branch, parked branches on premises whose bits have been burned (good starting points for new work), sets that include retired or burned bits, prior-use checks that are stale or missing, and early board columns growing faster than material is moving forward.
