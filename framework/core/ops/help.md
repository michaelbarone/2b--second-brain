---
name: help
kind: core-op
load-before: Operation: help
commands:
  - {"name": "help", "args": "[module or recipe]", "description": "Show the module and recipe menu, or what this vault has enabled"}
---

# Operation: help \<optional: module or recipe name\>

1. **Before `init-vault` has run** (no `2b-instructions.md` yet): show `core/catalog.md` as the module menu, with its Recipes as the faster starting point. `help <recipe>` shows just that recipe's modules and rationale.
2. **In an initialized vault:** show the catalog entries for the enabled modules only, then a quick reference of what's available here: the kernel's operation table plus each enabled module's operations from the module index. Always include `check-for-updates`, `update-vault`, `add-use-case`, `remove-use-case`, `config` and `memory`, whichever modules are enabled.
3. **`help <module>`:** show that module's catalog entry and its `modules/<slug>/module.md` (folders, operations, boundaries), whether or not it's enabled. Every module is installed in `_2b/framework/modules/`, so this works offline and is a good way to decide whether to enable one.
4. **Tooling reminder:** if `youtube-transcript-api` isn't installed (see `core/ops/tooling.md`), mention that it's the most reliable way to get video transcripts and offer to install it, on the user's yes only. If no browser-automation tool driving a real, authenticated browser is available either, mention that one is the fallback when the library fails (see `core/ops/ingest.md`). Mention each at most once per session.
