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
| <First name>'s topics | The other person. Never changed by the agent, except approved overlap numbers |
| <Your name>'s topics | The user; the agent adds only approved items |
| Goals | Both. Goal blocks (`templates.md`), open ones carried with their success criteria; criteria are agreed in the 1:1 and never added, reworded or removed by the other person's agent |
| Action items | Both. Checkboxes; open items carried, ticked ones stay |
| Notes | Both, during the meeting; approved post-meeting lines marked with their source |
| Work review | The agent only, rewritten each prep (when on) |
| Focus responsibilities (year section, optional) | The user, through approved `focus-update` changes; never the other person's agent |

**Focus responsibilities** (`cadence.py focus`; with `focus: true` the section is created with each year section, and `occurrence` reports `focus-missing` for a year made before): a roles line (each role linked to its shared copy when it has one), a table (`F<n>` and the responsibility; from which role and item, such as `QA engineer C2`, or `Own`; how often; since) and dated change lines. Each change needs its why; a role item or focus ID that isn't there is refused, never guessed. A new year carries the list without its change lines. Professional Base's role pages hold what every holder of a role does.

`cadence.py occurrence` returns the sections the agent may write (`write-allowed`); pass them to `shared_doc.py` as `--allowed`. **The goal tracker** is rebuilt by `cadence.py goals` from the occurrence sections: a table row per goal with set and target dates, status, last discussed (linked to that occurrence) and closed. **Last discussed** counts only occurrences where the goal had progress bullets, a status change or a criteria change, never one it was merely carried into; a reopened goal loses its closed date.

**What the agent never does here:** edit the other person's topics (beyond approved overlap numbers), change or remove anyone's line, delete or rename sections, or change a past occurrence except through the approved post-meeting update. A browser assistant may do one step a connector can't, after which the record is read again and checked.

## Prep additions

- Role changes since the last occurrence (Professional Base) proposed as topic lines, and the person's focus responsibilities.
- Goals with status and each goal's success criteria met and open, flagging at-risk, blocked and stale ones (not discussed in three occurrences) and any open goal with no criteria yet.
- The work review summary (blocked, stale, finished since last time worth recognizing).
- Role checks from Professional Base for the person's roles, private unless the role says shared.
- Suggested topics from the person's own 1:1 items in the library first, then other sources.

## Wrap additions

- Goal progress, status and criteria from the summary as `goal-update` proposals: `{goal, status, progress, criteria, criteria-done, criteria-change: [{from, to, why}]}` (`goal: "new"` with `text` for a new goal). Every criteria change needs its why; a `from` that matches no open criterion is refused, never guessed. Criteria ticked in the record count as met without a proposal. Approved ones are applied with `cadence.py goal-apply`, then written with `shared_doc.py next`; the goal tracker is rebuilt.
- Focus responsibilities agreed, changed or dropped as `focus-update` proposals; approved ones applied with `cadence.py focus --file`, then written (or inserted after the Goal tracker the first time).
- The first 1:1 with a new report follows the first-1:1 questions in Professional Base's `guidance.md`, and its answers are proposed for the person's contact page (private section).
