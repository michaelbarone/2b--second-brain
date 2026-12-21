---
name: feedback-bit
kind: module-op
module: stand-up-comedy
load-before: Operation: feedback-bit
commands:
  - {"name": "feedback-bit", "args": "<bit>", "description": "Give craft feedback on a bit's current version"}
---

# Operation: feedback-bit

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: feedback-bit <bit>`: give craft feedback on the bit's `## Current` (see Craft feedback) and set `feedback-version`. Normally triggered by the wrap-up offer and also available directly.

## Reference

- **Craft feedback (on request, or at wrap-up):** structural notes on a bit, written in a `> [!feedback]` callout in the bit's `## Feedback` section and dated with the version reviewed. Never edited into the user's text.
  - **What it covers:** economy of the setup (anything the joke doesn't need), whether the punch word lands at the very end, clarity of the misdirection and of the assumption the audience has to make, room to grow (tag chances, act-out moments, callback links to other bits), and whether the bit earns its `runtime`.
  - **When:** only when the user asks for it, or when the user accepts it in the wrap-up offer (below). Never unprompted during drafting.
  - **Going stale:** feedback covers one version. It's marked outdated once `current-version` moves past `feedback-version`.
