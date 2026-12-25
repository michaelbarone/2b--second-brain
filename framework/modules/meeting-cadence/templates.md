---
name: meeting-cadence-templates
kind: module-reference
module: meeting-cadence
load-before: creating a meeting record, an occurrence, a local record page or a project page
---

# Meeting Cadence: templates

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

The module scaffolds no pages; records and project pages are made per series. Its pages live under `Work/`, outside the Wiki layers, so it adds no section to `Wiki/Index.md`. Occurrences are built by `cadence.py occurrence` from the templates below, which hold the same section names.

## Conventions in every record

- **Occurrence headings:** "Week of YYYY-MM-DD" (the Monday) for weekly series, "YYYY-MM-DD" otherwise, newest first. 1:1 records group occurrences under a heading per year ("2026"), each with a Goal tracker first (records of 1:1s the user leads only), then, when the user keeps one for a report, Focus responsibilities (`cadence.py focus`):

  ```
  Roles: QA engineer
  | Responsibility | From | How often | Since |
  | F1 Write a test plan for each release | QA engineer C2 | Per event | 2026-03-02 |
  | F2 Run the weekly bug triage | Own | Weekly | 2026-05-11 |
  Changes:
  - 2026-05-11 (Week of 2026-05-11): added F2 "Run the weekly bug triage" · why: taking it over from the lead
  ```
- **Finished items** are ticked (or struck through, or start with ✅ or `[x]`); they're never carried. Open items keep their checkbox, with "(carried from <date>)": the occurrence's date, a weekly one's Monday, matching its "Week of" heading. A line that only says there's nothing ("None", "N/A", "No blockers") isn't carried.
- **Topic headings** carry people's names: "<First name>'s topics" for the other person, "<Your first name>'s topics" for the user ("Their topics" and "My topics" in older records are still read).
- **Goals** (1:1 records) are blocks, the ID stable for the goal's life:

  ```
  Goal G<n>: <one sentence>
  Set: YYYY-MM-DD · Target: YYYY-MM-DD · Status: <Not started | On track | At risk | Blocked | Done | Dropped>
  Success criteria:
  - [ ] <one checkbox per criterion>
  - ✅ <a met criterion> (done week of YYYY-MM-DD)
  - ↺ <old wording> (changed YYYY-MM-DD: <why>)
  - [ ] <the new wording>

  Progress this week:
  - <bullet>
  ```

  Met criteria carry as ✅ lines; a criterion changed in a 1:1 keeps its ↺ line in that occurrence only. Project records keep goals and milestones as plain lines.
- **The goal tracker** (1:1 records, top of each year) is a table: goal, set, target, status, last discussed (linked to that occurrence) and closed.
- **Approved post-meeting lines** end with their source, e.g. "(from the transcript)".

## Record templates

| Template | Occurrence sections |
|---|---|
| `1on1` (1:1 the user leads) | <First name>'s topics; <Your name>'s topics; Goals; Action items; Notes; Work review (when on) |
| `1on1-own-doc` (1:1 the other person leads, the user's own document) | <First name>'s topics; <Your name>'s topics; Support needed; Feedback requested; Goals; Action items; Notes |
| `project` | Goals and milestones; Status since last time; Decisions; Risks and blockers; Action items; Open questions; Notes; Work review (when on) |
| `standup` | Since last time; Next; Blockers; Action items |
| `retro` | Action review; the format's columns (Continue, Stop, Puzzle by default); Agreed actions |
| `architecture-review` | Proposals (each: problem, options considered, recommendation, trade-offs and risks); Questions and concerns; Decisions (each with its reasons); Follow-ups |
| `planning` | Last period and carry-over; Capacity; Goal; Candidate items (each ready or not: scope, acceptance criteria, estimate); Dependencies and risks; Commitment; Open questions and actions |

What carries: Goals and Action items (1:1s); Goals and milestones, Risks and blockers, Action items, Open questions (project); Blockers and Action items (standup); Agreed actions into the next Action review (retro); Follow-ups (architecture review); Open questions and actions (planning).

## Page templates

### Local record: `Work/Cadence/<series>/<series> Record.md`

A series' record when it has no shared document. The series key in the name keeps page names unique across the vault. No title heading: Obsidian shows the file name, and the year and occurrence headings are the record's structure.

```markdown
---
type: meeting-record
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
tags: [type/meeting-record, status/active]
aliases: []
series: <series key>
visibility: <the series' visibility>
their-doc: "<URL>"        # only for a 1:1 whose other-person document is kept as a link
---

Their document (a link only, never read or written here): [<Series name>](<URL>)
```

The "Their document" line appears only with `their-doc`.

Created by the first prep (`cadence.py occurrence`), never by hand. Occurrences (and, for 1:1s, year sections) are added below by `shared_doc.py insert`.

### Project page: `Work/Cadence/<project>/<project> Project.md`

Created by the first prep of any series in the project (`cadence.py occurrence`, which says so in `created-project-page`), never by hand.

```markdown
---
type: project-context
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
tags: [type/project-context, status/active]
aliases: []
project: <project context ID>
visibility: shared:<project>
start: <YYYY-MM-DD>
end: <YYYY-MM-DD or empty>
link: <where it's tracked, or empty>
status: active
---

# <Project name>

## Goals and milestones

## Decisions

## Risks

## Series

## Closing summary
```
