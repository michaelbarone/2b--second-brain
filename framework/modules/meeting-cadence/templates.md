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

- **Occurrence headings:** "Week of YYYY-MM-DD" (the Monday) for weekly series, "YYYY-MM-DD" otherwise, newest first. 1:1 records group occurrences under a heading per year ("2026"), each with a Goal tracker first.
- **Finished items** start with `[x]` (or ✅); they're never carried. Open items carry with "(carried from <date>)".
- **Goals:** `G<number> <goal> (status: on-track | at-risk | blocked | done | dropped; target: YYYY-MM-DD)`, the number stable for the goal's life.
- **Approved post-meeting lines** end with their source, e.g. "(from the transcript)".

## Record templates

| Template | Occurrence sections |
|---|---|
| `1on1` (1:1 the user leads) | Their topics; My topics; Goals; Action items; Notes; Work review (when on) |
| `1on1-own-doc` (1:1 the other person leads, the user's own document) | Their topics; My topics; Support needed; Feedback requested; Goals; Action items; Notes |
| `project` | Goals and milestones; Status since last time; Decisions; Risks and blockers; Action items; Open questions; Notes; Work review (when on) |
| `standup` | Since last time; Next; Blockers; Action items |
| `retro` | Action review; the format's columns (Continue, Stop, Puzzle by default); Agreed actions |
| `architecture-review` | Proposals (each: problem, options considered, recommendation, trade-offs and risks); Questions and concerns; Decisions (each with its reasons); Follow-ups |
| `planning` | Last period and carry-over; Capacity; Goal; Candidate items (each ready or not: scope, acceptance criteria, estimate); Dependencies and risks; Commitment; Open questions and actions |

What carries: Goals and Action items (1:1s); Goals and milestones, Risks and blockers, Action items, Open questions (project); Blockers and Action items (standup); Agreed actions into the next Action review (retro); Follow-ups (architecture review); Open questions and actions (planning).

## Page templates

### Local record: `Work/Cadence/<series>/Record.md`

A series' record when it has no shared document. No title heading: Obsidian shows the file name, and the headings are the record's structure.

```markdown
---
type: meeting-record
series: <series key>
visibility: <the series' visibility>
created: <YYYY-MM-DD>
---
```

Occurrences (and, for 1:1s, year sections) are added below by `shared_doc.py insert`.

### Project page: `Work/Cadence/<project>/project.md`

```markdown
---
type: project-context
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
