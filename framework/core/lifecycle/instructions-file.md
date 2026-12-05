---
name: instructions-file
kind: lifecycle
load-before: init-vault, update-vault, add-use-case, remove-use-case, migrate, repair (any write to 2b-instructions.md's marked regions or _2b/lock.json)
---

# The instructions file, module index and lock file

How `2b-instructions.md` and `_2b/lock.json` are laid out. Every lifecycle operation that writes either one follows this file.

## `2b-instructions.md`

The one file every agent reads in full at the start of a session. Keep it small: everything else loads on demand.

```markdown
# 2b-instructions.md — <vault name>

2b framework release <release> · enabled modules: <slug>, <slug>, … · framework files in `_2b/framework/`
If `_2b/framework/` is missing or its manifest isn't release <release>, follow the session-start framework
check below before anything else. Release zip: https://github.com/michaelbarone/2b--second-brain/releases/download/v<release>/2b-framework-v<release>.zip

## Purpose

<one or two sentences from the interview>

<!-- 2b:begin kernel release=<release> -->
<core/kernel.md, body only (no frontmatter), copied unchanged>
<!-- 2b:end kernel -->

<!-- 2b:begin module-index release=<release> -->
## Enabled modules
<one entry per enabled module, generated as below, bases before the flavors that require them>
<!-- 2b:end module-index -->

## Vault config

- citation-rigor: <tier>            (only if a Research flavor is enabled)
- output-folder: <name>             (only if renamed from Outputs)
- git-check-interval: <interval>    (only if set)
- digest-topics: <topics>           (only if the user wants digest)

## Vault extensions (local)

This vault's own additions to core or to a module. Each line is dated and tagged with what it extends, e.g. `- 2026-12-10 [module: travel-planning] …` or `[core: ingest]`. An extension may add to or tighten a rule, never loosen a boundary. Updates never change this section.

## Vault memory

What this vault has learned, one line per memory in `_2b/memory/`. See `core/ops/memory.md`.

## Style

<tone from the interview; default: direct and practical>
```

**Ownership:**
- **Framework-owned:** the header lines, and everything between a `2b:begin` marker and its `2b:end`. Lifecycle operations regenerate these whole. Nobody else edits them.
- **Vault-owned:** every other section. Lifecycle operations never change them, except: `init-vault` writes them the first time, `Operation: config` changes `## Vault config`, `migrate` fills them from a 4.x file, and memory index lines are added and removed by the memory rules.
- **Before regenerating a marked region,** compare it with what it should contain (the kernel file of the installed release, or the index generated from the lock file). If it differs, someone edited inside it: show the difference and offer to move it into `## Vault extensions (local)` or a memory before regenerating. Never drop it silently.

## Module index entries

Generated from each enabled module's `modules/<slug>/module.md` frontmatter. One entry per module, about 5 short lines:

```markdown
- **<title> <version>** (<kind>; requires <slugs>) — `modules/<slug>/module.md`
  - Folders: `<folder>/`, …
  - Operations: <op>, <op>, … — each in `modules/<slug>/ops/<op>.md`, or in `module.md` if it has no ops folder
  - Load before: anything under <its folders and fixed pages>; its operations; hooks into <op>, <op> (each hook in `module.md` or `modules/<slug>/hooks/<op>.md`)
  - Always: <one line per `always` entry>
```

Leave out a line that would be empty (e.g. no `Always`, no core hooks). The entry copies `always` lines word for word, never rephrases them.

**Module frontmatter fields** used here: `name` (slug), `title`, `version`, `kind` (`standalone`, `base`, `flavor`), `requires` (slugs), `citation-rigor` (flavors only), `folders`, `operations`, `load-before` (`paths`: folders and fixed pages that trigger loading; its own operations always do), `hooks` (operation, core or another module's → file), `always` (list of one-line boundaries).

## `_2b/lock.json`

```json
{
  "release": "5.0",
  "core": "5.0",
  "installed": "2026-12-10",
  "updated": "2026-12-10",
  "enabled": ["research", "projections", "due-diligence"],
  "modules": { "research": "2.0", "projections": "3.0", "due-diligence": "4.1" },
  "files": { "core/kernel.md": "<sha256>", "…": "…" },
  "standard-files": { "app.json": { "version": "1.3", "decision": "adopted" } },
  "history": [ { "date": "2026-12-10", "from": null, "to": "5.0", "by": "init-vault" } ]
}
```

- `files` is copied from the installed release's `manifest.json` (every file under `_2b/framework/` and its sha256). `update-vault` compares the files on disk against it to find in-place edits.
- `modules` records each enabled module's version at install or last update, so `update-vault` can say which modules changed.
- Written only by lifecycle operations. If it's missing, the header line of `2b-instructions.md` gives the release and enabled modules, and the repair step rebuilds it.

## Agent stub files

`CLAUDE.md`, `AGENTS.md`, `.cursorrules` and `GEMINI.md` at the vault root (plus any other the user asks for), each:

```markdown
# Stub — see `2b-instructions.md`

This vault's operating rules live in `2b-instructions.md`. Read that file in full before doing anything
else here; it says which other files to read for each task. This file exists only so agent tools that
look for this filename by convention find their way there.
```

Rewriting the stubs is safe at any time. Plain files are used instead of symlinks, since symlinks need extra rights on Windows and don't survive a zip.
