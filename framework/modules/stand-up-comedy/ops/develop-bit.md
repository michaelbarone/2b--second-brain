---
name: develop-bit
kind: module-op
module: stand-up-comedy
load-before: Operation: develop-bit
commands:
  - {"name": "develop-bit", "args": "<idea or premise or bit>", "description": "Develop an idea or premise into a bit"}
---

# Operation: develop-bit

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: develop-bit <idea or premise or bit>`: (1) turn an Inbox idea into a premise page if it isn't one yet, stating the premise back in the user's words; (2) check for duplicates in the vault (existing premises and bits with the same topic or angle, including burned ones) and surface related bits as callback or chunk candidates; (3) suggest branches in a `> [!suggestion]` callout, which the user promotes; (4) for a chosen branch, create the Bit page and structure the user's material into setup / punchline(s) / tags / act-outs, keeping their wording as-is; (5) propose `sets-up` / `callback-to` links for the user to confirm; (6) if a clear research opening shows up (a factual claim, a possibly dated or niche reference, a thin premise), offer the matching topic research in one line; (7) move or create the board card. Revisions to an existing bit follow the versioning rules above. Craft feedback and the prior-use check are **not** run here. They come from the wrap-up offer when work moves on, or from a direct request.
