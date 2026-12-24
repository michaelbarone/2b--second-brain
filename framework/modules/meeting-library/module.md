---
name: meeting-library
title: Meeting Library
version: 3.2
kind: standalone
requires: []
replaces: [meeting-transcript-ingestion]
folders: []
operations: [sync-meetings, meeting-series, meetings, reject-meeting, ingest-meeting]
load-before:
  paths: [Work/Meetings/]
hooks:
  ingest: ops/ingest-meeting.md
  health: module.md
  publish: module.md
  archive: module.md
  person-remove: module.md
always:
  - "Ask about redaction or exclusion before writing any meeting transcript into Raw/."
  - "Meeting material reaches an output only when the meeting's visibility allows that output's audience; queries for an audience go through library.py query --audience."
config: true
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": false, "without": "sync, summaries in the library and queries don't run and say so; handed-over transcripts still go through ingest-meeting"}
  - {"kind": "connector", "name": "calendar", "required": false, "without": "only handed-over files are stored, matched by their own metadata or by asking"}
  - {"kind": "connector", "name": "meeting transcripts", "required": false, "without": "transcripts and meeting notes are handed over as files or pasted"}
setup:
  - {"key": "meeting-intake", "ask": "Should meetings be synced into a library from your calendar and transcript tools, or only handed over one at a time? (Sync keeps a private library under Work/Meetings/; you can switch later.)", "options": ["manual", "sync"], "default": "manual", "folders": {"sync": ["Work/Meetings/"]}}
scaffold: [Raw/_Meeting Transcript Template.md]
---

# Meeting Library

**Module version: 3.2**

**Use case:** meetings pulled into the vault once and summarized once, so prep, follow-ups and people work read short summaries instead of re-reading transcripts; and any meeting can still be ingested into the wiki as a source. Formerly Meeting Transcript Ingestion (2.2), whose `ingest-meeting` is kept unchanged. Standalone: it needs no other module. With Professional Base enabled, attendees and the people in summaries are resolved through its identifiers; without it, by page name in `Contacts/` or `People/`.

- **Folders:** with `meeting-intake: sync`, `Work/Meetings/`, outside the Wiki layers: not indexed, not linted as Wiki pages, never published. Transcripts ingested into the wiki land in `Raw/` as before.
- **Settings:** `_2b/config/meeting-library.json` (schema `modules/meeting-library/config.schema.json`), through `Operation: config meeting-library` or `meeting-series`: the `series`, the `ignored` list, `user-ids` (the user's own emails or names, when Professional Base isn't there to say), `sync` (first window 28 days, 3 days' overlap, 7 days' retry, notes or transcript preferred) and `summary` (`max-quote-words`).
- **Sources:** the calendar, transcript tools and notes documents are registered sources (`core/ops/sources.md`); a series' `sources` names a source or set ID.
- **When enabled:** the `meeting-intake` question. With `sync`, offer to add the first series (`meeting-series add`) and to schedule `sync-meetings` (`Operation: schedule add`); later is fine.

## The store

One folder per meeting, `Work/Meetings/<series>/<YYYY-MM-DD> <title>/` (handed-over meetings with no series go under `handed-over/`):

- the raw files, each named by kind and date (`transcript 2026-12-03.txt`, `notes 2026-12-03.md`), kept as copied;
- `meeting.json`: event and recurring IDs, start and end, attendees (with their page where resolved), series, type, visibility, project, files with their source, item ID, modified date and checksum, status, processed markers, outputs that used it;
- `summary.json` and the readable `summary.md`, written only by `library.py summary`.

`Work/Meetings/index.json` and `Meeting Index.md` list every meeting with its status (`needs-notes`, `needs-summary`, `summarized`, `rejected`, `no-recording`); only the script writes them. Nothing in the store is edited by hand; `library.py index` rebuilds the index from the folders.

**Changed cloud copies:** when a transcript or notes document is fetched again and its content changed, it's kept as a new dated file beside the old one, the meeting goes back to `needs-summary`, and the outputs recorded with `library.py used` are listed for review.

## Series and matching

A series is a meeting worth keeping: a key, a name (the citation label), a meeting type (`1on1-user-leads`, `1on1-other-leads`, `standing-group`, `project`, `ceremony`, `other`), a visibility, a match rule, its sources, an optional project and `not-before` date. Other modules point to a series by key (Meeting Cadence adds its prep settings in its own file).

- **Matching** by recurring event first, then title and attendees (at least half of a rule's attendees), first match wins. A match on title or attendees alone is low-confidence and raised for correction.
- **Attendee fallback** when nothing matches: one of the user's reports, a 1:1 the user leads; the user's manager or anyone above, a 1:1 the other person leads; mostly one group's members (a `group` context in the source registry), that standing group; two or more people and a project's name in the title, that project; otherwise unclear. The fallback needs Professional Base for reports and managers.
- **Found meetings:** a meeting no series matches is stored only when the user says so. Ask, batched with the other unclear items: track meetings like it from now on (a new series), keep just this one, skip it, or never ask again (the `ignored` list). Unattended, the question waits in `Routines/Pending.md` and nothing of its content is read.

## Summaries

Read the meeting's files, leaning on the preferred source (`sync.prefer`) and using the other to confirm and fill gaps. The summary has an `overview` (one or two sentences), `key-points`, `decisions`, `tasks` (owner, text, a due date only when one was said) and `open-questions`, each with the `people` it is about, and `sources-read`.

- **People** are page names where they resolve, otherwise the names as heard, filled in whenever someone is discussed, so queries by person work.
- **Owners only when clear:** transcript speakers are often anonymous; when the conversation doesn't make the owner clear, the owner is `unclear` and the user is asked at the next review of the meeting.
- **Short and paraphrased:** no quotation longer than `summary.max-quote-words`, no small talk. The script refuses a summary that breaks these rules and says why.

## Visibility and citations

- **Each meeting has its series' visibility** (`private` by default; `handed-over` meetings are `private` unless the user says otherwise), and everything drawn from it inherits it (`core/ops/visibility.md`).
- **Queries for an audience filter first:** `library.py query --audience <label>` returns only meetings that audience may see, and counts the rest without naming them.
- **Citations** are the series name and the date ("Sprint Retro 2026-12-03"). A shared output names a meeting as its source only when its audience was in the room; otherwise the citation stays in chat and private pages.
- **An item about someone from another person's 1:1** is marked with whose 1:1 it came from, so it's never passed on unattributed.
- Nothing from the library is copied elsewhere unless the user asks.

## Operations

- `Operation: sync-meetings [--since <date>]`: `modules/meeting-library/ops/sync-meetings.md`.
- `Operation: meeting-series [add | change | close | list]`: `modules/meeting-library/ops/meeting-series.md`.
- `Operation: meetings [question]`: `modules/meeting-library/ops/meetings.md`.
- `Operation: reject-meeting <meeting>`: `modules/meeting-library/ops/reject-meeting.md`.
- `Operation: ingest-meeting <transcript file | paste | library meeting>`: `modules/meeting-library/ops/ingest-meeting.md`.

## Scripts

Run as `<python command> -E -P _2b/framework/modules/meeting-library/scripts/library.py <command> --vault <vault root>` (`core/ops/tooling.md`): `match --items <file>`, `window [--since <date>]`, `add --meta <file>`, `summary <meeting> --file <file>`, `reject <meeting> --reason <text>`, `used <meeting> --by <page> [--mark <name>]`, `relabel --series <key>`, `status`, `finish [--to <date>]`, `query [--person] [--owner] [--series] [--type] [--project] [--text] [--since] [--until] [--audience] [--meeting]`, `show <meeting> [--files]`, `index`, `migrate`. The agent makes the connector calls and writes summaries; the script does matching, storage, indexes and queries. Without Python, say that sync and queries need it.

## Hooks

- **Health:** `library.py status`; report meetings waiting for a summary, meetings past the retry window, and settings errors. The connector checks are core's.
- **Publish:** Vault Publishing always leaves out `Work/Meetings/`.
- **Archive:** a closed series' folder may be archived as a whole; single meetings aren't archived. Raw transcript pages archive like any Raw source.
- **Person-remove** (with Professional Base): offer to close the person's 1:1 series (`meeting-series close`); their meetings stay.

**Migration note (from 2.2 to 3.0):** Meeting Transcript Ingestion is now Meeting Library; `update-vault` enables it in place of the old module. Existing `Raw/` transcript pages and the template stay as they are, and `ingest-meeting` works as before. Ask the new `meeting-intake` question. If the vault has meeting transcripts in `Raw/` and the answer is `sync`, offer `library.py migrate` to list them so the user can choose which to register in the library; nothing is moved or rewritten.

- **Recommended plugins:** none required beyond core; Bases or Dataview to browse `summary.md` pages by series and date.
