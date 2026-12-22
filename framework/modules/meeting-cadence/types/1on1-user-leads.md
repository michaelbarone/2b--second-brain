---
name: meeting-cadence-1on1-user-leads
kind: module-reference
module: meeting-cadence
load-before: preparing, checking or wrapping a 1:1 the user leads
---

# Type: 1:1 the user leads

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

Direct reports, and skip-level 1:1s downward at a lower cadence.

## Record

A shared document per person from the `1on1` template (`modules/meeting-cadence/templates.md`) on Google Docs or Confluence, or a local page when there's no shared document:

- **A section per year,** newest first, holding a **Goal tracker** and **a section per occurrence**, newest first ("Week of <Monday>" for weekly series, the date otherwise). In Confluence, child pages per year and occurrence, each title carrying the series name, since titles must be unique within a space.
- **The last section is the Agent guide** (`agent-guide`).

| Section | Who writes it |
|---|---|
| Their topics | The other person. Never changed by the agent, except approved overlap numbers |
| My topics | The user; the agent adds only approved items |
| Goals | Both. Open goals carried, in the form `G<number> <goal> (status: ...; target: YYYY-MM-DD)` |
| Action items | Both. Open items carried; a finished item starts with `[x]` |
| Notes | Both, during the meeting; approved post-meeting lines marked with their source |
| Work review | The agent only, rewritten each prep (when on) |

`cadence.py occurrence` returns the sections the agent may write (`write-allowed`); pass them to `shared_doc.py` as `--allowed`. **The goal tracker** is rebuilt by `cadence.py goals` from the occurrence sections: one line per goal with set and target dates, status, last discussed and closed.

**What the agent never does here:** edit the other person's topics (beyond approved overlap numbers), change or remove anyone's line, delete or rename sections, or change a past occurrence except through the approved post-meeting update. A browser assistant may do one step a connector can't, after which the record is read again and checked.

## Prep additions

- Goals with status, flagging at-risk, blocked and stale ones (not discussed in three occurrences).
- The work review summary (blocked, stale, finished since last time worth recognizing).
- Role checks from Professional Base for the person's roles, private unless the role says shared.
- Suggested topics from the person's own 1:1 items in the library first, then other sources.

## Wrap additions

- Goal progress and status from the summary, proposed for Goals; the goal tracker rebuilt.
- The first 1:1 with a new report follows the first-1:1 questions in Professional Base's `guidance.md`, and its answers are proposed for the person's contact page (private section).
