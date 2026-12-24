---
name: follow-up-tracker
title: Follow-up Tracker
version: 1.2
kind: standalone
requires: [professional-base, meeting-library]
folders: [Work/Tracker/]
operations: [update-tracker, tracker, threads]
load-before:
  paths: [Work/Tracker/]
hooks:
  health: module.md
  review: module.md
  publish: module.md
  archive: module.md
  person-remove: module.md
always:
  - "The tracker is private: nothing from it is posted, sent or written anywhere shared without the user's yes for that action."
  - "Only the user closes, drops or reopens a tracker item or closes a thread; the agent marks items looks-done with cited evidence."
config: true
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": true, "without": "the tracker can't be read or changed; the agent says so"}
  - {"kind": "connector", "name": "chat", "required": false, "without": "no chat items, mentions or reminders; meetings and watched documents still feed the tracker"}
  - {"kind": "connector", "name": "work tracker", "required": false, "without": "no ticket changes as evidence that an item is handled"}
  - {"kind": "connector", "name": "documents", "required": false, "without": "watched documents aren't read"}
---

# Follow-up Tracker

**Module version: 1.2**

**Requires Professional Base (people, relationships, working days) and Meeting Library (meetings as a source).**

**Use case:** one private place for the user's own follow-ups, so nothing said in a meeting or a message gets lost: what they said they'd do, need to raise with someone, are waiting on, or should keep an eye on. Meeting Cadence reads it for each prep and the pre-meeting check, and its wraps propose items for it. It never writes anywhere shared.

- **Folders:** `Work/Tracker/`: `items.json` (the items, the source of truth), `threads.json`, `state.json` (runs and per-source cursors), `mentions.json` (mention counts per channel: counts and locators only, never message text), and the readable views `Tracker.md` and `Threads.md`, regenerated after every change. All written only by `tracker.py`.
- **Settings:** `_2b/config/follow-up-tracker.json` (schema `modules/follow-up-tracker/config.schema.json`), through `Operation: config follow-up-tracker`: `first-run-days` (14), `untouched-days` (30), `due-soon-working-days` (3), `priority-rules`, `watched` sources with their priority and what to look for, `reminders` (the source of the user's messages to themself, and whether to offer closing them in the tool), `recommend` (mentions and runs before a channel is suggested as watched).
- **When enabled:** no setup questions. Offer to register the reminders source and any watched documents (`Operation: config sources`), and to schedule `update-tracker` in the daily rhythm (`Operation: schedule add`). In a vault with `work-options`, Professional Base's `work-setup` does both.

## Items

| Type | Meaning | Person |
|---|---|---|
| `todo` | Something the user said they'd do, or accepted when asked | Who it's for, if anyone |
| `raise` | A topic to bring up with someone, reminders included | Required |
| `waiting` | Something the user asked of someone and is waiting on | Required |
| `aware` | Something to know or watch, no action yet | Optional |

- Each item has short actionable text, its person (a contact page), priority (`top`, `high`, `normal`), an optional horizon (`today`, `this-week`, `this-month`, `this-quarter`), a due date only when one was stated, a thread, links, dated notes, its status and every **source** with its citation, link, date and visibility.
- **First aware** is the earliest source's date, not the day a run found it, and moves earlier when an older source turns up; ages are counted from it. Every item mentioned in chat names its source and its age.
- **Status:** `open`, `looks-done` (with cited evidence), `done`, `dropped`. Only the user sets done or dropped, and reopens.
- **New items are written without asking** by `update-tracker` (they're the user's own private notes), and every new item is listed in the report for correction. Duplicates of open items become notes on them. Items from meeting wraps follow Meeting Cadence's Wrap Review instead.
- **Visibility** is combined from the item's sources (`core/ops/visibility.md`): an item from a standing group stays `contained:<group>`; anything worth raising elsewhere becomes a private `raise` item for one person, never content in another context's output. `tracker.py list --audience` returns only what an audience may see.
- **Priority** comes from `priority-rules`, an ordered list matched on source or set, meeting series or type, the person's relationship to the user (manager, level above, report), item type or due date; the first match wins, then a watched source's own priority, then `normal`. The user can change any item's priority by hand. A due date never raises priority unless a rule says so.

## Threads

Long-running topics across meetings and contexts, owned here: an ID (with a standing group's prefix when it's the group's), title, summary, state (`active`, `parked`, `closed`; only the user closes), visibility, documents, dated notes and links to threads in other contexts, whose titles show only in the user's private views. Items carry a thread tag; the view groups them by thread. When untagged items keep landing on one person and topic, `tracker.py threads suggest` finds them and the agent proposes a thread.

## Operations

- `Operation: update-tracker`: `modules/follow-up-tracker/ops/update-tracker.md`.
- `Operation: tracker [show | edit ...]`: `modules/follow-up-tracker/ops/tracker.md`.
- `Operation: threads [list | add | park | close | show <id>]`: `modules/follow-up-tracker/ops/threads.md`.
- A `todo` can become a `Projects/` card on request (`tracker.py promote`); the card is made by core Projects and the item links to it.

## Scripts

`tracker.py` (`<python command> -E -P _2b/framework/modules/follow-up-tracker/scripts/tracker.py <command> --vault <vault root>`): `run start | finish | status`, `cursor get | set`, `add`, `list`, `edit`, `note`, `looks-done`, `close`, `report`, `threads add | note | status | list | show | suggest`, `mentions add | recommend`, `promote`, `view`, `check`.

## Hooks

- **For Meeting Cadence:** prep reads `tracker.py list --person <page>` (or `--thread`) and `threads list`; approved wrap proposals are applied with `add` and `threads note`.
- **Health:** `tracker.py check`: items whose person or thread doesn't exist, and whether the last run completed.
- **Review:** looks-done items waiting for the user, items untouched past `untouched-days`, and suggested watched sources (`mentions recommend`).
- **Publish:** Vault Publishing always leaves out `Work/Tracker/`.
- **Archive:** closed items older than a year may be moved out of `items.json` into a dated file under `Work/Tracker/`, on the user's yes.
- **Person-remove** (Professional Base): list the person's open items for the user to reassign, reword or drop.

- **Recommended plugins:** none.
