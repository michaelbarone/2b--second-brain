---
name: lint
kind: core-op
load-before: Operation: lint
commands:
  - {"name": "lint", "args": "", "description": "Check the Wiki's health: broken links, orphans, missing tags and labels, stale pages"}
---

# Operation: lint

Health-check the wiki:

- Contradictions and stale claims.
- Orphan pages (no inbound links).
- Broken backlinks and orphaned references — a page can have working inbound links elsewhere and still contain an outbound link to something that no longer exists.
- Wikilink targets containing a `/` — almost always the folder-path mistake described in Conventions above, not a legitimate page name. Flag every instance directly; it's a distinct, mechanically-detectable pattern worth its own fast check rather than relying on the general broken-link scan to happen to catch it.
- Aliased wikilinks in table rows with an unescaped pipe (`[[Page|alias]]` inside `| … |`), which split the cell. Fix mechanically to `[[Page\|alias]]`.
- Block-reference citations (`[[Page#^id]]`) whose `^id` doesn't exist on the target page. For a video transcript's `^tMMSS` IDs, fix mechanically by pointing at the paragraph that contains that time (the nearest earlier ID). Report others for the user to fix.
- Duplicate page names: two notes, `.base` or `.canvas` files with the same filename in different folders, or an alias matching another page's name or alias. Skip template files (`_Template.md`, `_<Kind> Template.md`). Report each with the links it makes ambiguous. Renaming is confirmed with the user, never automatic, and updates every link in the same pass.
- Raw-file ingestion coverage: a source saved into `Raw/` but never actually worked into the wiki (caught by cross-checking `Raw/` against `Wiki/Log.md`'s ingest entries).
- Stale articles: no update in 90+ days and no longer clearly relevant — flag for review, don't auto-archive. Archiving is done deliberately, with confirmation, through `Operation: archive`.
- Skip `_2b/` entirely, except for the vault memory checks in `core/ops/memory.md`, which run as part of every lint.
- Archived content: skip everything inside `Archived/`. Links on live pages marked `*(archived)*` or converted to `(deleted …)` text aren't broken links, and neither are links in append-only pages such as `Wiki/Log.md`. Flag any live page whose name matches an archived page's.
- Entities or concepts mentioned 3+ times with no page.
- Pages missing a `#type/*` or `#status/*` tag.
- A `visibility` value that isn't a valid label, or names a context missing from `_2b/config/sources.json` (see `core/ops/visibility.md`; `visibility.py check` tests one).
- Summaries missing from `Wiki/Index.md`.
- Outputs claims lacking citations.
- Entity-referencing frontmatter fields (`author`, `creator`, `company`, etc.) stored as plain text instead of wikilinks.
- Concepts or Entities pages containing speculative language that belongs in `Wiki/Arguments/` instead.
- Module-specific checks appended by each active module (e.g. board-card-vs-status-field consistency, sponsor deadlines vs. attention dashboard).

Report findings. Fix mechanical issues directly. Ask before rewriting major pages. Suggest new article/source candidates the audit surfaces, rather than only reporting problems.

**Automating this:** rather than re-running `lint` manually each time, schedule it: a `Routines/` page with `operation: lint` and `every: 4w` (see `core/ops/schedule.md`) runs it unattended on that cadence; fixes it would make go to the pending queue, so it only reports.
