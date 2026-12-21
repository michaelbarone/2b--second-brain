---
name: vault-publishing-templates
kind: module-reference
module: vault-publishing
load-before: creating any Vault Publishing page, or scaffolding the module
---

# Vault Publishing: page templates

Part of Vault Publishing: read `modules/vault-publishing/module.md` first.

## Scaffolded pages

None: `init-vault` creates no folder or page for this module.

**Created by operations, not scaffolded:**
- `Published/Publish Config.md`: written by the first `Operation: publish` from its setup answers (and rewritten by `publish setup`), from the Publish Config template below.
- `Published/<YYYY-MM-DD>/`: the export files, laid out in `ops/publish.md`. They are outside the vault and carry no vault frontmatter or tags.

### Publish Config: `Published/Publish Config.md`

Values shown are the defaults; setup asks about each and writes the user's answers.

```markdown
---
type: publish-config
created: <today>
updated: <today>
tags: [type/publish-config, status/active]
aliases: []
vault-title:
vault-description:
include: []                     # folders to export
include-full: []                # vault-relative paths or globs exported in full
include-full-acknowledged: []   # Raw file paths the user agreed to export in full
audience: public                # public or org: pages whose visibility this audience doesn't allow are left out
exclude-folders: [Inbox/, Projects/, Archived/, Published/]   # plus each module's Publish behavior exclusions
exclude-tags: []
module-exclusions: []
source-budget: 50               # Gemini Notebook free plan
plan:                           # recorded only once the user names one
retention: 5                    # most recent exports kept
quote-limit-words: 25
last-export:                    # YYYY-MM-DD
---

# Publish Config

Settings for `Operation: publish`. Change them with `Operation: publish setup`; only the user adds, widens or removes `include-full` entries.
```
