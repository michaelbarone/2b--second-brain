---
name: standard-files
kind: core-op
load-before: init-vault scaffold; update-vault; editing .obsidian/app.json or .obsidian/graph.json
---

# Standard files

Ready-made files placed into a vault's own folders, so every vault looks and behaves the same with no manual configuration. Each one ships as a real file in `standard-files/`. The table below gives its target, its version and what the standard owns in an existing file (**Apply**): `whole-file`, one named key (e.g. `color-groups`), or `keys` (only the keys the standard lists, merged into the file). A standard file may include entries for folders a given vault doesn't have, e.g. graph colors for modules that aren't enabled. Those entries match nothing and are harmless.

| File | Target | Version | Apply | Supersedes |
|---|---|---|---|---|
| `standard-files/app.json` | `.obsidian/app.json` | 1.4 | keys | `/Index/`, `/Log/`, `/_Template/` (ignore filters from the earlier core app settings), `/_Template\.md$/` (1.3 and earlier) |
| `standard-files/graph.json` | `.obsidian/graph.json` | 1.3 | color-groups | — |

- **`app.json`:** Obsidian app settings that put core conventions into Obsidian's own behavior. Line numbers on; non-markdown files visible. Attachments land in `Assets/` and new notes in `Inbox/`. New links are wikilinks by page name, updated automatically when a page is renamed. The ignore filters ("Excluded files") keep machine-maintained and meta files, the framework and memory folder (`_2b/`), archived topics (`Archived/`) and published exports (`Published/`, Vault Publishing) out of search, the graph view and unlinked mentions. They still appear in the file explorer. Entries for folders a vault doesn't have match nothing. Each filter is anchored to an exact file or folder, because an entry wrapped in slashes is a pattern that can match anywhere in a path.
- **`graph.json`:** color groups for the graph view, covering every core and module folder by what its layer does: evidence in teal, built knowledge in blue to violet, speculation in orange, finished output in green, work in yellow, unprocessed captures in red, plus status overrides (e.g. `#status/contradiction-open`) that win over folder color. Obsidian uses the first group that matches, so the order is status overrides, specific subfolders, broad folders. Paths are quoted with a trailing slash (`path:"Raw/"`) so a folder name can't match part of a filename. Display and force settings are defaults for a vault with no `graph.json` yet; view state Obsidian rewrites itself (`scale`, `close`, `search`) is left out. Excluded files don't appear in the graph, so `_2b/` needs no group.

## How a standard file is applied

- **Target doesn't exist yet:** write it as given. Rare at setup: Obsidian creates `.obsidian/app.json` and `graph.json` as soon as the folder is opened as a vault, so `init-vault` normally takes the path below.
- **During an update,** a new version of a standard the vault already adopted is applied without asking (the accepted update is the confirmation), except for a key the user had set to a different value, which is shown and asked about. A declined standard isn't offered again. Everything below applies to a standard the vault hasn't decided on yet.
- **Target already exists** (`init-vault` in a vault Obsidian already opened, or a standard not yet decided): **never overwrite silently.** For each standard file whose version differs from the one recorded in `_2b/lock.json`, or that has none recorded:
  1. **Ask whether to set the standard as this vault's default**, showing what differs: entries the standard would add, change or remove, and any of the vault's own entries that aren't in the standard.
  2. **Offer three choices.** (a) **Adopt the owned part**: only what Apply names is replaced, and everything else in the file is kept. For `color-groups`, the vault's own display and force settings stay; any custom groups not in the standard are listed, and the user decides per group whether to keep it, with kept groups placed ahead of the standard ones so they still take effect. For `keys`, only the listed keys are set and every other key is untouched. A listed key that already has a different value is shown and changed only on confirmation, since it's likely a deliberate choice. A list value (e.g. `userIgnoreFilters`) is merged: the standard's entries are added, the vault's own entries are kept, and only entries named under Supersedes are removed. (b) **Replace the whole file** (not offered for `keys`, since the file also holds settings the standard doesn't own). (c) **Skip.**
  3. **Confirm before writing,** then record the outcome in `_2b/lock.json` under `standard-files` (version and `adopted`, `replaced` or `declined`). A declined version isn't offered again; a newer version is.
- **`_2b/` in the ignore filters:** if the user skips `app.json`, say that `_2b/` will then show in Obsidian search and the graph, and offer to add just that one entry.
- **If Obsidian is open:** Obsidian holds some settings in memory and can write its own copy back over the new file. Ask the user to close any open view that uses the file (for `graph.json`, the graph view) before the write, and to reopen it after.
- **A custom output folder** (`output-folder` other than `Outputs`, `Findings`, `Playbooks`, `Deliverables` or `Recommendations`) gets no color from the standard graph file; `init-vault` may offer a custom color group for it, kept ahead of the standard groups.
