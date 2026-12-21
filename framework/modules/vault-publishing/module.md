---
name: vault-publishing
title: Vault Publishing
version: 3.0
kind: standalone
requires: []
folders: [Published/]
operations: [publish]
load-before:
  paths: [Published/]
hooks:
  archive: module.md
always:
  - "Never upload, share or send an export, or create or change a notebook."
  - "Never finish a publish whose leak or format check failed."
---

# Vault Publishing

**Module version: 3.0**

**Use case:** export a vault's content as one versioned set of self-contained files that a Gemini Notebook can take as sources, for sharing with people who don't have vault access. Standalone module that depends only on core. Claude builds and checks the files; the user uploads them, creates and shares the notebook, and chooses who sees it. Claude never uploads, shares or sends anything.

- **Folders:** `Published/` holds `Publish Config.md` and one dated folder per export (`Published/<YYYY-MM-DD>/`). Created by the first publish, not by `init-vault`'s scaffold.
- **Outside the vault:** Obsidian hides `Published/` from search, graph view and unlinked mentions (see the standard `.obsidian/app.json`). Every operation except `publish` treats `Published/` as outside the vault, the same way it treats `Archived/`: nothing in it is read, linked to or checked, and vault operations always use the original notes. Export files are exempt from the unique-page-name rule, since nothing links to them and every dated folder repeats the same names.
- **One export per vault, versioned.** Each run copies the latest dated folder to a new one, then rewrites only the files whose content changed. Older exports stay readable without going back through git history. A second publish on the same day replaces that day's folder after confirmation. Exports are committed to git like any other vault content.
- **Config page:** `Published/Publish Config.md` (frontmatter: `type: publish-config`, `vault-title`, `vault-description`, `include`, `include-full`, `include-full-acknowledged`, `audience`, `exclude-folders`, `exclude-tags`, `module-exclusions`, `source-budget`, `plan`, `retention`, `quote-limit-words`, `last-export`). Written by the first run's setup questions, read by every later run. `Operation: publish setup` reruns the questions. Defaults:
  - **Excluded folders:** `Inbox/`, `Projects/`, `Archived/`, `Published/`, plus every folder a module's `**Publish behavior:**` line excludes. Setup asks about each, and the user can add others.
  - **Always excluded:** `Wiki/Index.md`, `Wiki/Log.md`, `Routines/`, `Ecosystem.md`, `Dashboard.md`, template pages (`_Template.md`, `_<Kind> Template.md`), `2b-init.md`, `2b-instructions.md` and the agent pointer files.
  - **Raw:** not exported in full by default; cited through the Sources file (see Citing sources). A file matched by an `include-full` entry is the only exception.
  - **Source budget:** 50 files (Gemini Notebook's free plan). `plan` is recorded only once the user names one.
  - **Retention:** the 5 most recent exports.
  - **Quote limit:** 25 words.
- **Audience and visibility:** `audience` is who the export is for, `public` (default) or `org`; setup asks. A page with a `visibility` the audience doesn't allow is left out (see `core/ops/visibility.md`): a `public` export leaves out every page with a visibility, and an `org` export keeps only `org` pages among them. Pages without a visibility follow the rules below unchanged. Left-out pages are counted in the report, never named. The check runs `visibility.py allowed --audience <audience> --keep-unlabelled` on the collected pages; an `include-full` entry never overrides it.
- **Migration note (from 2.x to 3.0):** the next `publish` asks the new audience question once and writes the answer to `Publish Config.md`; until then, `public` applies. Existing exports change only if some pages already carry a `visibility`.
- **Frontmatter addition (any page):** optional `publish: false` keeps a page out of every export. A page without the field is published if its folder and tags allow it. The field is only ever set to `false`.
- **Full-document list:** `include-full` lists the documents whose complete content must travel with every export: core documents, source files, projections. Each entry is a vault-relative glob:
  - an exact path (`Raw/R - Franchise Disclosure Document.md`);
  - a folder, all files under it (`Projections/**`);
  - a partial name, where `*` matches any characters within one file or folder name and `**` matches any number of folders (`Projections/*.md`, `Outputs/Projections/*.xlsx`, `Raw/*Franchise*`).

  Entries are matched again on every run, so a pattern picks up files added since the last export. A matched file is exported in full even from an excluded folder such as `Raw/`, `Projections/` or `Outputs/`: its entry overrides folder, tag and Raw defaults for the files it matches, and nothing else. It never overrides `publish: false`, a module exclusion or the meeting-transcript ban. A file a pattern matches but one of those rules keeps out is skipped and listed in the report. `_Template.md` pages and anything under `Published/` or `Archived/` never match.
  - **Exported as:** each matched file becomes its own file under `Full Documents/`, named after the source file (with its parent folder added when two matched files share a name), and keeps that name from one export to the next. Its text goes through the normal self-contained link and citation transformation. A file exported in full is left out of the content files, so its text appears once. A Raw file exported in full keeps its `01 Sources.md` entry, which notes where its full text is.
  - **Spreadsheets** (`.xlsx`, `.csv`) are converted to markdown: one section per sheet, a table of the computed values (not formulas), and each cell's source note (citation and confidence label, as a Projections workbook carries them) as a list under its table. A sheet too wide to read as a table is split by column groups, keeping the row labels in each part. The original file is not copied.
  - **Other non-markdown files** are copied byte-for-byte when Gemini Notebook supports their type. An unsupported file stops the run with a warning; it's never silently omitted.
  - Each exported file counts against the source budget. A pattern can match many files, so the Collect preview shows each entry's match count.
- **Third-party text in full:** a Raw file is someone else's work, and a full export republishes it to everyone the notebook is shared with, which is why the default is a short quote. The first time an entry matches a given Raw file, say so and ask before exporting it. The yes is recorded by path in `include-full-acknowledged`, so it isn't asked again. Until then, that file is cited through `01 Sources.md` only. The user's own notes, projections and outputs need no acknowledgment.
- **Finding and recording full documents:** first-run setup asks which documents must be present in full, including any under an excluded folder, and offers patterns for groups (e.g. "every projection" → `Projections/*.md` and `Outputs/Projections/*.xlsx`). Each entry's current matches are shown before it's saved. Every later `publish`:
  - lists files newly matched by an existing entry as **new full documents**; they're exported without a further question (except a Raw file's one-time acknowledgment);
  - reviews the collected pages' links, embeds and citations for likely full-document candidates that are absent or reduced to a Sources entry, and shows each with its path, why it's left out, and its proposed exported name. The user decides whether to add its exact path or a pattern to `include-full`. That decision is written to `Publish Config.md`, so future exports repeat it;
  - stops for correction when an exact-path entry matches nothing (it was moved or renamed), and warns, without stopping, when a pattern matches nothing.

  Removing or narrowing an entry requires confirmation, showing which documents leave the next export.
- **Tags:** `#type/publish-config` on the config page. Pages under `Published/<date>/` carry no vault tags, since they're outside the vault.
- **Known limitation (manual upload):** a file uploaded by hand is a fixed copy. Replacing it in a notebook means removing the old source and adding the new one, so earlier chat answers that cited it may lose their citation link. Unchanged files keep theirs. Stable bundling is what keeps this to as few files as possible.
- **Archive behavior:** archived pages drop out of the next export like any excluded page, and appear under removed in its Changes list. `Published/` and `Publish Config.md` can't be archived. Deleting old exports is handled by `publish`'s retention step, not `Operation: delete`.
- **Boundaries addition:**
  - Never upload, share or send an export, and never create or change a notebook. The user does all of that.
  - Never finish a publish whose leak or format check failed.
  - Never name an excluded page anywhere in an export, including the About page.
  - Never export a Raw file's full text unless an `include-full` entry matches it and the user has acknowledged it; never export a meeting transcript in full.
  - Only the user adds, widens or removes `include-full` entries. Never turn an exact path into a pattern, or broaden a pattern, without the user asking; suggest the exact path by default.
  - Never delete an old export without confirmation.
- **Recommended plugins:** none required.
- **Operations:** each has its own file; read it before running the operation.
  - `Operation: publish` (`ops/publish.md`): builds and checks a new export.
- **Other files:** `templates.md`, read before creating any Vault Publishing page, or scaffolding the module.
