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

<one entry per enabled module, generated as below, in module order>

<!-- 2b:end module-index -->

## Vault config

- citation-rigor: <tier>            (only if a Research flavor is enabled)
- output-folder: <name>             (only if renamed from Outputs)
- git-check-interval: <interval>    (only if set)
- digest-topics: <topics>           (only if the user wants digest)
- command-adapters: <on | off>      (asked at setup; see core/ops/standard-files.md)
- <setup key>: <answer>             (one line per enabled module's setup question, e.g. crm-log: per-contact)

## Vault extensions (local)

This vault's own additions to core or to a module. Each line is dated and tagged with what it extends, e.g. `- 2026-12-10 [module: travel-planning] …` or `[core: ingest]`. An extension may add to or tighten a rule, never loosen a boundary. Updates never change this section.

## Vault memory

What this vault has learned, one line per memory in `_2b/memory/`. See `core/ops/memory.md`.

## Style

<tone from the interview; default: direct and practical>
```

**Ownership:**
- **Framework-owned:** the header lines, and everything between a begin marker and its end marker. Lifecycle operations regenerate these whole. Nobody else edits them.
- **Finding the regions:** a marker is a whole line on its own, exactly `<!-- 2b:begin kernel release=<release> -->`, `<!-- 2b:end kernel -->`, `<!-- 2b:begin module-index release=<release> -->` or `<!-- 2b:end module-index -->`. Match whole lines only, never a substring: framework text may mention the markers in passing. Each marker sits on its own line with one blank line between it and the region's content, before and after (`<!-- 2b:begin kernel ... -->`, blank line, kernel body, blank line, `<!-- 2b:end kernel -->`).
- **Vault-owned:** every other section. Lifecycle operations never change them, except: `init-vault` writes them the first time, `Operation: config` changes `## Vault config`, `add-use-case` and `update-vault` add answers to new module setup questions to `## Vault config`, `migrate` fills them from a 4.x file, and memory index lines are added and removed by the memory rules.
- **Before regenerating a marked region,** compare it with what it should contain (the kernel file of the installed release, or the index generated from the lock file). If it differs, someone edited inside it: show the difference and offer to move it into `## Vault extensions (local)` or a memory before regenerating. Never drop it silently.

## Module index entries

Generated from each enabled module's `modules/<slug>/module.md` frontmatter and this vault's setup answers in `## Vault config`. One entry per module, about 5 short lines:

```markdown
- **<title> <version>** (<kind>; requires <slugs>) — `modules/<slug>/module.md`
  - Folders: `<folder>/`, …
  - Operations: <op>, <op>, … — each in `modules/<slug>/ops/<op>.md`, or in `module.md` if it has no ops folder
  - Load before: anything under <its folders>, <its fixed pages>; its operations; hooks into <op>, <op> (each hook in `module.md` or `modules/<slug>/hooks/<op>.md`)
  - Always: <one line per `always` entry>
```

- **Module order** (index, header line, Index sections and scaffolding): bases first, in dependency order (Research before Projections), with any module a base requires placed before it (Personal CRM before Professional Base), then any non-base module that other enabled modules require, before them (Meeting Library before Meeting Cadence), then the other enabled modules in the order the user confirmed them; a module added later goes at the end.
- **No `requires`:** write `(<kind>)`, e.g. `(standalone)`.
- **Folders:** the module's `folders`, plus any folders its setup answers add (a setup question's `folders` for the chosen answer). Leave the line out if there are none. The Load before line's paths are the module's `load-before` `paths` plus those same answer folders.
- **Hooks:** list hooks into core operations and into operations of enabled modules only. A hook into a module that isn't enabled is left out (it comes back when that module is enabled, since `add-use-case` regenerates the index).
- **Other files** a module has (`templates.md`, reference files) aren't listed: its `module.md` says when to read each.
- Leave out a line that would be empty (e.g. no `Always`). The entry copies `always` lines word for word, never rephrases them.

**Module frontmatter fields** used here: `name` (slug), `title`, `version`, `kind` (`standalone`, `base`, `flavor`), `requires` (slugs), `replaces` (slugs of earlier modules this one takes over, which `update-vault` swaps for it; the build refuses a replaced slug that still exists as a module), `citation-rigor` (flavors only), `folders`, `operations`, `load-before` (`paths`: folders and fixed pages that trigger loading; its own operations always do), `hooks` (operation, core or another module's → file), `always` (list of one-line boundaries), `setup` (questions asked when the module is enabled; see below), `scaffold` (pages created when it's enabled, each from its `templates.md` or `module.md`), `config` (`true` when the module has `config.schema.json` and reads its settings from `_2b/config/<slug>.json`; see `core/ops/config.md`, Central settings), `needs` (runtimes, packages and connectors it uses, one JSON object per line; see `core/ops/health.md`).

## Module setup questions

A module's `setup` frontmatter lists the choices it needs when it's enabled, one per line as a JSON object:

```yaml
setup:
  - {"key": "crm-log", "ask": "Log interactions on each contact's page, or as separate pages in Interactions/?", "options": ["per-contact", "interactions-folder"], "default": "per-contact", "folders": {"interactions-folder": ["Interactions/"]}}
```

- `key`: the `## Vault config` key the answer is stored under. `ask`: the question, in plain words. `options`: the allowed answers; without `options` the answer is free text (`default` may then be `none`). `default`: used when the user says "defaults" or skips. `folders` (optional): extra folders created only for that answer. `scaffold` (optional): pages created only for that answer, keyed the same way.
- **Asked by** `init-vault` (Interview step 6), `add-use-case`, `update-vault` (questions new in a release) and `migrate`, once per question. Skip a question the user's purpose already answers, and say what was assumed. "Use the defaults" answers them all.
- **Stored** in `## Vault config` as `<key>: <answer>`. The module's text reads it from there. A missing key means the default.
- **Changed later** only through `Operation: config <key> <answer>`, which shows what the change means (folders to add, pages to move) and asks before moving anything.
- **New in an update:** if an updated module adds a question, `update-vault` asks it once, or the user takes the default.

## `_2b/lock.json`

```json
{
  "release": "5.0.2",
  "core": "5.1",
  "installed": "2026-12-10",
  "updated": "2026-12-10",
  "enabled": ["research", "projections", "due-diligence"],
  "modules": { "research": "2.0", "projections": "3.0", "due-diligence": "4.1" },
  "files": { "core/kernel.md": "<sha256>", "…": "…" },
  "standard-files": { "app.json": { "version": "1.3", "decision": "adopted" } },
  "history": [ { "date": "2026-12-10", "from": null, "to": "5.0.2", "by": "init-vault" } ]
}
```

- `files` is copied from the installed release's `manifest.json` (every file under `_2b/framework/` except `manifest.json` itself, with its sha256). The manifest's separate `stubs` map covers the "not set up yet" stub files at the zip's root; they aren't copied into `lock.json`, since `init-vault` replaces them. `update-vault` compares the files on disk against it to find in-place edits.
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
