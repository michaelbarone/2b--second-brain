---
name: people-management
title: People Management
version: 1.4
kind: standalone
requires: [professional-base, meeting-cadence]
folders: [Work/People/]
operations: [person-history, person-summary, upward-points, person-note, people-draft, review-prep, backfill-timeline]
load-before:
  paths: [Work/People/]
hooks:
  person-add: hooks/person.md
  person-remove: hooks/person.md
  wrap-meetings: hooks/cadence.md
  prep-meetings: hooks/cadence.md
  health: module.md
  review: module.md
  publish: module.md
  archive: module.md
always:
  - "Everything under Work/People/ is private: it's never published, posted, shared or quoted to anyone but the user."
  - "A judgment about a person (observation, win, concern, feedback, raise-up) is written only after the user approves that note; nothing is gathered about anyone for its own sake."
  - "The agent never rates anyone, calls readiness, averages across criteria, compares people, or treats activity counts, response times or presence as evidence."
config: true
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": true, "without": "timelines, notes and review prep don't run; the agent says so"}
  - {"kind": "connector", "name": "calendar", "required": true, "without": "timelines are built from the library alone, so moved, declined and cancelled 1:1s aren't told apart; notes and review prep still work"}
---

# People Management

**Module version: 1.4**

**Requires Professional Base (people, relationships, working hours, guidance for outputs) and Meeting Cadence (1:1 series, records, briefings, Wrap Review; it brings Meeting Library).**

**Use case:** a private, cadence-by-cadence history of each person the user manages, and of the user's own career: how the 1:1s went, what the records showed, notes taken when something worth noting came up, and early flags. From that record, on request, it drafts feedback and development plans and prepares the material for a performance review or a promotion. It doesn't do the review: the user writes it and decides any rating.

- **Folders:** `Work/People/<person>/` per person: `timeline.json`, `notes.json`, `goals.json` and the readable `<person> Timeline.md`; `Work/People/Team Overview.md`, the team overview (flags first, then each person's last entry). All written only by `people_mgmt.py`, all `private`.
- **Settings:** `_2b/config/people-management.json` (schema `modules/people-management/config.schema.json`), through `Operation: config people-management`: `flags` (each on or off, with its threshold), the `rubric` review prep is arranged by when no company rubric is registered (levels, assessment areas with expectations per level, the 1-5 meanings of what evidence looks like), `references` (the company's rubric and ladder source IDs, read first), `summary-period` (default `quarter`) and `history-entries` (6).
- **When enabled:** no setup questions. Offer `timeline: true` for each report (a contact page field), and to register the company's rubric and ladder as sources (`Operation: config sources`). Later is fine. In a vault with `work-options`, Professional Base's `work-setup` does both.

## Who it covers

A contact page with `timeline: true` gets a timeline and notes: reports by default, and anyone else the user turns it on for (a skip-level, a mentee, a dotted-line report). The user's own page (`self: true`) always gets the career record. A timeline follows the person's 1:1 series (the Cadence 1:1 that names them, or the page's `timeline-series`; for the user, the 1:1 their manager leads) and starts on the page's `timeline-start` or the first 1:1 held. The page's `level` is the person's level in the rubric.

## The timeline

- **One entry per period at the 1:1 cadence, never sparser,** more when a period held more than one meeting: the 1:1's status (held, held (moved), no record, not held, declined by them, declined by the user, moved out, no 1:1, upcoming), days since the last 1:1 held, the meeting's library citation, whether it was wrapped, the briefing's path and, after a wrap, a **snapshot** of the record: goals with status and success criteria open, met and changed, open action items, topics and the person's focus responsibilities (from the record's year section, or for the user's own, their contact page). A missed period gets its entry with what's known, never a guessed reason.
- **Notes** are dated, kind-tagged and sourced: facts (reschedule, time off) are written directly; observations, wins, concerns, feedback, raise-up notes, context and goal notes only once the user approves each one. The person's own words are marked "as written" until something corroborates them.
- **Goals** live in the 1:1 record, where both people work on them (Meeting Cadence's goal blocks, with their success criteria). This module keeps only private metadata per goal ID in `goals.json`: `ladder-criteria` (what the goal shows against the ladder), the sharing level for roll-ups (`none` by default, `manager`, `team`) and private notes.
- **Flags,** each on or off in `flags`: a gap since the last 1:1 held (10 days for a weekly series, scaled to the cadence, not counting holidays and the person's time off), repeated misses (2 of the last 4 periods moved, declined or skipped), a goal at risk or blocked, a stalled goal (no progress and no criterion met across 2 records), an action item open across 3 records. Each flag carries its evidence. Role checks come from Professional Base roles.
- **Frozen** when the person leaves (`person-remove`): no more entries or flags; everything is kept.

## Nothing is gathered for its own sake

There's no evidence store and no collection drive. A wrap proposes a note only when a clear win, concern or piece of feedback came up; most wraps propose nothing. Review prep finds what it needs when asked, from what's already on record: the timeline and its snapshots, notes, the library and the tracker.

## Outputs

All drafted in chat in Professional Base's Chat output layout, every item cited, saved privately only on request, never posted. The company's references come first (read live, cited with link and date); otherwise Professional Base's `guidance.md`, and the output says which.

| Output | Content |
|---|---|
| History | Flags first, then the last entries newest first, with their notes |
| Performance summary | Since the period start: cadence and gaps, goals and how they moved (criteria met and changed, with the reasons), focus responsibilities added or dropped, delivery and wins, concerns and patterns citing the flags, open follow-ups; their roles' core responsibilities as context |
| Upward talking points | For the user's own 1:1 or a standing group: people with flags, wins, concerns and raise-up notes; anything from a 1:1 labelled sensitive and raised only in the user's own words |
| Written feedback, development plan | Built from what's on record, cited, never from memory, in the guidance's structures; manager-only notes kept separate |
| Review prep | What's on record, arranged by the rubric's areas, for the user to write the review from; not a review |

## Review prep

The framework doesn't do performance reviews. On request, `review-prep` gathers what the user needs to write one:

- **The rubric:** the company's first (`references.rubric`, read live and cited), then the user's configured `rubric`, then the fallback; the output says which.
- **Per assessment area:** the expectations at the person's level and the next, the evidence that matches (cited, dated, outcome or level evidence kept apart), counter evidence, and areas with nothing on record in the period.
- **Roles as context, apart from the rubric:** the person's roles from Professional Base's role pages (core responsibilities, extra criteria for senior or lead holders, the company references) and their focus responsibilities with when each was added or dropped. A role says what the job does; the rubric or ladder says how well and at what scope. A gap against a role or focus responsibility is never a grade by itself: it's raised and coached in the 1:1 first.
- **Context:** goals and how they moved, cadence and gaps, flags, open follow-ups, and earlier coaching notes on any area where the evidence is thin, so nothing comes as a surprise.
- **Never:** a rating, a readiness call, an average across areas, or review text. The script refuses items that are activity counts, response times, presence or comparisons between people, and items without a source, citation and date.
- **Promotion** (`--promotion`): the same against the next level's expectations. **The user's own** self-review or promotion: the same on their page.

## The user's own career record

The self page gets the same timeline, notes and goals, fed by wins and feedback the user received in meetings, delivered work and their manager's 1:1 record. The outputs point at the user: history, review prep for their own self-review or promotion, a development plan, talking points for their own 1:1. No feedback requests are sent to anyone.

## Operations

- `Operation: person-history <person>`: `modules/people-management/ops/person-history.md`.
- `Operation: person-summary <person> [since]`: `modules/people-management/ops/person-summary.md`.
- `Operation: upward-points [series]`: `modules/people-management/ops/upward-points.md`.
- `Operation: person-note <person> <note>`: `modules/people-management/ops/person-note.md`.
- `Operation: people-draft <feedback | development-plan> <person>`: `modules/people-management/ops/people-draft.md`.
- `Operation: review-prep <person> [--promotion]`: `modules/people-management/ops/review-prep.md`.
- `Operation: backfill-timeline <person> [since]`: `modules/people-management/ops/backfill-timeline.md`.
- The career record is these operations on the user's own page. Joiners and leavers are Professional Base's `person-add` and `person-remove`, which this module hooks.

## Scripts

`people_mgmt.py` (`<python command> -E -P _2b/framework/modules/people-management/scripts/people_mgmt.py <command> --vault <vault root>`): `people`, `timeline build | snapshot | freeze`, `note add | list`, `flags`, `history`, `summary`, `upward`, `goals [set]`, `review-prep`, `view`, `check`. It reads 1:1 records through Meeting Cadence's `cadence.py` and Professional Base's `shared_doc.py`, and meetings through Meeting Library's index.

## Hooks

- **Meeting Cadence wraps and prep:** `modules/people-management/hooks/cadence.md` (timeline and snapshot at each wrap of a timeline person's 1:1, `person-note` proposals in Wrap Review, flags and up to two suggested notes in prep).
- **Person-add and person-remove:** `modules/people-management/hooks/person.md`.
- **Health:** `people_mgmt.py check`: settings, timeline people with no 1:1 series, folders with no contact page.
- **Review:** each timeline person's flags (`people_mgmt.py flags`).
- **Publish:** Vault Publishing always leaves out `Work/People/`.
- **Archive:** a frozen timeline's folder may be archived as a whole, on the user's yes.

- **Recommended plugins:** none.
