---
name: sources
kind: core-op
load-before: reading, adding or changing a registered source; reading a company reference; writing a source-status header; Operation: config sources
---

# Source registry

Shared sources that modules read from (calendars, chat channels, shared documents, wiki spaces, tracker projects, transcript stores, company references) are registered once, in `_2b/config/sources.json`, and referred to by ID. The file is central settings (see `core/ops/config.md`, Central settings), with the schema `core/config/sources.schema.json`, and is changed only through `Operation: config sources` or by the user's hand. A vault with no registered sources has no file.

## What it holds

- **`sources`:** one entry per source: a stable `id` (lowercase kebab-case, never reused), `kind` (`calendar`, `chat-channel`, `shared-doc`, `doc-folder`, `wiki-space`, `tracker-project`, `transcripts`, `video-playlist`, `reference`, `other`), `name` (shown in reports), `connector` (the connector name modules use in `needs`), `locator` (channel ID, URL, project key), `visibility` (see `core/ops/visibility.md`; missing counts as `private`), `status` (`active` or `retired`; missing means active), `added`, `notes`. A `reference` also has `reference-type` (`ladder`, `rubric`, `policy`, `charter`, `other`). A source no longer used is retired, never removed, so old citations still resolve.
- **A file instead of a connector:** `connector: file` with `locator` a path (in the vault, or absolute) to an export the user keeps current, such as a calendar exported as JSON or iCalendar. Operations read the file where they'd call the connector, and say how old it is when it's more than a day old. It satisfies a module's `needs` for that kind of connector.
- **`sets`:** named lists of source IDs (`"weekly-leads": {"description": "...", "sources": [...]}`) that modules point to, such as a meeting series' sources or one person's extra sources, so one change reaches everything that uses the set.
- **`contexts`:** the groups, 1:1 pairs, projects and teams that visibility labels name: `id`, `kind` (`group` for `contained:<id>`; `pair`, `project` or `team` for `shared:<id>`), `name`, and optional `members` (contact page names). People's identities stay on their own pages, not here.

Per-person and per-group extra sources belong to the modules that use them, which point here by source or set ID.

## Rules

- **Adding a source only on the user's yes.** When a run finds a source tied to a contact, group or series that isn't registered (a new channel, document, wiki page, tracker project), it recommends adding it and shows the proposed entry; it never adds one itself. A yes is applied through `Operation: config sources`.
- **Check access first.** Before collecting, check each source the run needs. With the user present, say what can't be reached and ask before continuing with less. Unattended, carry on and say plainly what was missing. A source that couldn't be reached is never read as "nothing happened".
- **Source-status header.** Every output that reads registered sources starts with one line listing each source and its outcome, with each live source's cut-off where it has one, labelled **returned**, **checked and empty**, **permission denied**, **errored** or **not connected**: `Sources (2026-12-20 09:00): Leads chat returned (to 08:55) · Calendar not connected`. `sources.py header` writes it from the run's results. A module's chat rule may add its own emojis.
- **Cite and date.** Every claim from a source cites it; every output is dated.

## Company references

Career and hiring ladders, review rubrics, policies and group charters a company keeps, registered with `kind: reference`.

1. **Read live each time** they're used, and cite them with their URL and the date read. Without the reference (not registered, or unreachable), say so and use the generic guidance the module gives.
2. **Dated local record.** The first read, and any later read that finds the content changed, saves a Raw page, `Raw/R - <name> <YYYY-MM-DD>.md`, with `source-type: reference`, `source-id: <id>`, `source-url`, `retrieved: <date>`, the source's `visibility`, and `capture: full` (a full copy, when it's under five pages) or `capture: summary` (otherwise, with a line at the top saying it's a summary of the live document, not a copy). Raw pages stay immutable: a change makes a new record, never an edit to the old one. Outputs cite the record they were judged against, next to the live URL.
3. **Change impact.** When a new record is made, list the pages that cite the previous record, for the user to review; change nothing on them.

## Script

```
python -E -P _2b/framework/core/scripts/sources.py list --vault <vault root> [--set <id>] [--kind <kind>] [--all]
python -E -P _2b/framework/core/scripts/sources.py resolve <set id> --vault <vault root>
python -E -P _2b/framework/core/scripts/sources.py check --vault <vault root>
python -E -P _2b/framework/core/scripts/sources.py header --vault <vault root>   (run results as JSON on stdin)
```

`header` reads `{"as-of": "<time>", "results": [{"id": "<source id>", "label": "returned", "cutoff": "08:55", "detail": "<short note>"}]}`: each result names its source by `id` (or `name` for one not registered) and gives one of the five labels; `cutoff` and `detail` are optional.

`resolve` returns a set's active sources and any IDs in it that are unknown or retired. `check` finds what the schema can't: malformed or duplicate IDs, sets naming unknown or retired sources, visibility labels naming unknown contexts. `Operation: health` runs `check` with its settings check. Without Python, read the JSON directly and apply the same rules.
