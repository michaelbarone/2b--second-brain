---
name: meeting-cadence
title: Meeting Cadence
version: 1.10
kind: standalone
requires: [professional-base, meeting-library]
folders: [Work/Briefings/, Work/Cadence/]
operations: [prep-meetings, next-meeting, wrap-meetings, wrap-review, agent-guide]
load-before:
  paths: [Work/Briefings/, Work/Cadence/]
hooks:
  meeting-series: hooks/series-setup.md
  person-add: hooks/series-setup.md
  person-remove: hooks/series-setup.md
  health: module.md
  review: module.md
  publish: module.md
  archive: module.md
always:
  - "Nothing from a private source is written to a meeting record or sent until the user approves that specific item."
  - "The other person's sections of a meeting record are never written; a record is written only through shared_doc.py with the sections the meeting type owns."
config: true
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": true, "without": "prep, wraps and record writes don't run; the agent says so"}
  - {"kind": "connector", "name": "calendar", "required": true, "without": "prep and wraps cover only the series the user names, with a warning that the day's meetings weren't checked"}
  - {"kind": "connector", "name": "documents", "required": false, "without": "records are local pages under Work/Cadence/; shared documents can't be read or written"}
  - {"kind": "connector", "name": "work tracker", "required": false, "without": "no work review section and no work signals"}
  - {"kind": "connector", "name": "chat", "required": false, "without": "no direct-message context, and message drafts stay drafts"}
---

# Meeting Cadence

**Module version: 1.10**

**Requires Professional Base (people, working hours, shared documents, chat layout, guidance) and Meeting Library (series, intake, summaries, queries).**

**Use case:** getting ready for meetings and closing them out the same way every time, at any level: prep before, a quick check minutes before, and a wrap after that records outcomes and sets up the next occurrence. Five meeting types: a 1:1 the user leads, a 1:1 the other person leads, a standing group, a project meeting and a team ceremony.

- **Folders:** `Work/Briefings/<date>/<series> <date>.md`, each prep's private briefing; `Work/Cadence/<series>/`, a series' run log, section map, ceremony topic tracker and local record (`<series> Record.md`); `Work/Cadence/<project>/<project> Project.md`, a project's context page. Outside the Wiki layers, like all of `Work/`.
- **Settings:** `_2b/config/meeting-cadence.json` (schema `modules/meeting-cadence/config.schema.json`), shown and changed through `meeting-series` or `Operation: config meeting-cadence`: per series (keyed by its Meeting Library key) the cadence, people and their roles, the record, extra sources, style, message drafts, the work review and each type's settings; the shared `metrics` list; the `priority-mapping`; the `work-review` tracker, stale days and the projects whose keys are linked in record text (`link-projects`, `key-url`); `wrap` (`auto-add-tracker-items`, default false; `stale-reviews`, default 3); the `rhythm` (morning prep 07:30, check 15 minutes before, wrap 30 minutes after, end-of-day 17:30, look back at most 8 weeks); vault-local `shortcuts`.
- **When enabled:** no setup questions. Offer the first series (`meeting-series add`) and a morning `prep-meetings` schedule; with `work-options`, `work-setup` does both.

## Building blocks

| Term | Meaning |
|---|---|
| **Series** | A Meeting Library series of one of the five types, plus its prep settings here under the same key. One `meeting-series` operation sets up both |
| **Template** | The record layout an occurrence is made from (`modules/meeting-cadence/templates.md`) |
| **Occurrence** | One meeting of a series: a section in the record named "Week of <Monday>" for weekly series, the date otherwise |
| **Record** | Where the meeting's agreed content lives: a shared document (Google Docs, Confluence), the other person's document, or a local page; standing groups keep none |
| **Briefing** | The private, dated prep notes for one occurrence |
| **Thread** | A long-running topic across meetings, kept by Follow-up Tracker when it's enabled |

## Types

Each type's prep and wrap additions, record and owned sections are in its own file, read with the operation:

- 1:1 the user leads: `modules/meeting-cadence/types/1on1-user-leads.md`
- 1:1 the other person leads: `modules/meeting-cadence/types/1on1-other-leads.md`
- Standing group: `modules/meeting-cadence/types/standing-group.md`
- Project meeting: `modules/meeting-cadence/types/project.md` (interview loops are not part of this version)
- Team ceremony: `modules/meeting-cadence/types/team-ceremony.md`

## Carry-forward

- **Goals and unticked action items carry automatically** to the next occurrence; `cadence.py occurrence` does it. An action item carries as a checkbox marked "(carried from <date>)". A goal carries as its whole block with its ID, dates, status and success criteria: open criteria as checkboxes, met ones as "✅ <criterion> (done week of <date>)", changed ones (↺) left in their occurrence, progress empty. Goals with status Done, Dropped or Closed never carry; with no open goals, the next occurrence gets one placeholder goal to set together.
- **Finished means** ticked, struck through, or starting ✅ or `[x]`. The Google Docs read API doesn't report ticks, so prep and wraps also read the document's markdown export and pass it as `--checked <file>` to `occurrence`, `carry`, `goals`, `goal-apply` and `uncarry`. Carried lines that were already ticked where they came from (copied before the export was read) are removed with `cadence.py uncarry`, shown first and written only on a yes; nothing else is removed.
- **Work-item keys** in any text written to a record become links, only for the projects in `work-review.link-projects` (`cadence.py links`, and `occurrence`, `carry` and `goal-apply` do it themselves), so text such as `UTF-8` stays plain.
- **Focus responsibilities** (optional, `types/1on1-user-leads.md`): on a report's year section, changed through approved `focus-update` proposals (`cadence.py focus`), carried into a new year. The user's own: their contact page.
- **Topics never carry automatically.** At the wrap, `cadence.py carry` lists each open topic and the user sorts it: covered (nothing carries), partly covered (a reworded follow-up saying what's left) or not covered (carried as is). Carried topics go to the user's own topics, marked when they came from the other person's.
- **A missed occurrence** (moved, skipped, declined, time off) carries every open topic (`carry --missed`) and proposes one neutral line for that occurrence's notes, saying only what both people know.
- **No recording yet:** carry nothing and retry at the next wrap. Never guess what was said.

## The report

In Professional Base's Chat output layout:

- **Header:** when the context was gathered, each live source's cut-off and the source-status labels.
- **Per meeting,** in meeting order: the record's link and what prep changed; the other person's topics; goals with status and their success criteria met and open, flagging at-risk, blocked and stale ones and any open goal with no criteria; the work review summary; carried action items; then untracked items grouped by source (last meeting, messages, reminders, Meeting Library, extra sources).
- **From other people's meetings:** items about this person that came up elsewhere, listed separately for the user only, each with where it came up. If one is approved for the record, it's worded so it doesn't reveal who raised it, and the source never goes in.
- **Proposed for the record:** one numbered list across all meetings, each with its source and target section: "Reply with the numbers to add; nothing is written until you do."
- **Suggested topics:** two or three, drawn only from the above, each with its source.
- **Open tracker items** for the person, read only (Follow-up Tracker).
- **After any follow-up action** in the same session (an approved write, a closed or new tracker item, a note, a source checked again), save the briefing with what changed and only then show it again, so the saved notes and what's shown never differ. The saved briefing starts with a "Changed since you last saw this" list (`briefing save --changed <file>`); each module adds its own lines through its prep hook (Follow-up Tracker: tracker changes; People Management: notes written), and Cadence adds what a re-checked source showed.

## Work review

A section the prep owns and rewrites each time (`cadence.py work-review`): a header line saying when it was refreshed, from which tracker, what it covers and that it's overwritten each prep (so discussion points go under the topics), then a table of the person's or project's open work items plus those finished since the last occurrence: item (the key linked, then its priority code, `KEY (p1)`), summary, status, days in status and flags; in progress first, then to do, then done since last time; within each, highest priority first (on-hold priorities last), and the oldest in its status first among items of the same priority. A tracker priority named with a leading code ("P1 Major") shows that code; a name not in the mapping is shown as it is. **Days in status** comes from the date the item's status category last changed, so a move between two in-progress statuses doesn't reset it; the agent's tracker query supplies it. Flags: blocked (the item is flagged, or its status name contains "block", "on hold" or "waiting"), stale (in one status for `work-review.stale-days`, never for on-hold priorities), and finished since last time, worth recognizing. The flags show in the shared record, since they show the person what they already know; staleness is the user's prompt to check a priority, not a performance measure. Person- and role-specific checks come from Professional Base roles. On by default for a 1:1 the user leads and project meetings when a tracker is set.

## Wrap Review

Every proposal a wrap makes (tracker items, record and goal updates, carried topics, thread notes, message drafts, audience preferences, ceremony topics, follow-ups, focus responsibility updates, People Management's person notes) waits in `Work/Cadence/Wrap Review.md`, written by `cadence.py review` from `wrap-review.json`, so it can be answered in the wrap chat or any later one ("approve 1, 3; dismiss 2").

- Each proposal says which meeting it came from (cited), exactly what would change and where, why (the evidence, with its visibility) and when it was proposed.
- Approved proposals are applied through their scripts, then marked done; answers given anywhere update the file.
- Every wrap and every `update-tracker` run first cleans it: proposals that resolved themselves (already in the record or tracker, done with evidence, covered by a newer proposal) are cleared with the reason. A proposal more than one occurrence old is flagged stale, not removed; one still stale after `wrap.stale-reviews` reviews is offered for dismissal or archive (`Work/Cadence/wrap-review-archive.json`), moved only on a yes.
- With `wrap.auto-add-tracker-items: true`, tracker items skip review: they're added directly and listed for correction. Record writes always wait for approval.
- Unattended wraps add one line to `Routines/Pending.md` pointing to the file, with the count.

## Visibility and sharing

- Each series carries its library series' visibility; material goes into a record, a message or a briefing only where its visibility allows that output's audience (`library.py query --audience`, `visibility.py`). Briefings are `private`.
- Standing-group material (`contained:<group>`) reaches an individual only as a private "raise" item for the user, and the user's manager only through the user, labelled as group context and drafted only when the user picks it. It never feeds a team ceremony.
- Links between threads in different contexts show the other thread's title only in the user's private views.

## Operations

- `Operation: prep-meetings [day | series | person | all | next-week]`: `modules/meeting-cadence/ops/prep-meetings.md`.
- `Operation: next-meeting`: `modules/meeting-cadence/ops/next-meeting.md`.
- `Operation: wrap-meetings [meeting | since-last]`: `modules/meeting-cadence/ops/wrap-meetings.md`.
- `Operation: wrap-review [show | approve ... | dismiss ... | clear]`: `modules/meeting-cadence/ops/wrap-review.md`.
- `Operation: agent-guide [sync | status]`: `modules/meeting-cadence/ops/agent-guide.md`.
- `meeting-series` is Meeting Library's; this module adds its settings there (`modules/meeting-cadence/hooks/series-setup.md`).
- **Shortcuts** in `shortcuts` map a short name to an operation with arguments; offer them in the command adapters.

## Scripts

`cadence.py` (`<python command> -E -P _2b/framework/modules/meeting-cadence/scripts/cadence.py <command> --vault <vault root>`): `plan`, `occurrence`, `carry`, `goals`, `goal-apply`, `focus`, `uncarry`, `links`, `messages`, `section-map propose | save | check`, `work-review`, `briefing save | show`, `run record | last`, `topics add | event | action | action-set | status | list`, `project close`, `review add | list | decide | clean | clear | archive`, `guide`, `check`. Records are read and written through Professional Base's `shared_doc.py` (`sections`, `next`, `insert`, `guide`), meetings through Meeting Library's `library.py`.

## Hooks

- **Calls,** when the module is enabled: Follow-up Tracker's `tracker.py` (open items and threads at prep; items and thread notes from approved wrap proposals). Other modules hook `prep-meetings` and `wrap-meetings` with their own steps (People Management: timelines, flags and notes). Without them the step is skipped and the report says so in one line.
- **Health:** `cadence.py check`: settings, series without a library series, people without a page, unknown metrics, a missing section map. Also list 1:1 documents behind the current agent-guide version (`cadence.py guide`).
- **Review:** series with no prep or wrap in two of their cycles, and occurrences never wrapped (`cadence.py run last`).
- **Publish:** Vault Publishing always leaves out `Work/Briefings/` and `Work/Cadence/`.
- **Archive:** a closed series' folder under `Work/Cadence/` may be archived as a whole; briefings stay.

- **Recommended plugins:** none required; Bases or Dataview to browse briefings by date and series.

**Migration note (from 1.0 to 1.1):** nothing to run. 1:1 records keep working: one-line goals (`G<n> <goal> (status: ...; target: ...)`) and goal blocks without an ID are still read, and the next occurrence carries them in the block format with their IDs; "Their topics" and "My topics" headings are still read, and new occurrences use people's names. Every 1:1 document's agent guide shows as outdated until synced to version 2 (`agent-guide sync`, on a yes). The goal tracker becomes a table the next time a wrap rebuilds it.
