---
name: backfill-timeline
kind: module-op
module: people-management
load-before: Operation: backfill-timeline
commands:
  - {"name": "backfill-timeline", "args": "<person> [since]", "description": "Build a timeline back to a date from the calendar, the library and old records"}
---

# Operation: backfill-timeline \<person\> \[since\]

Part of People Management: read `modules/people-management/module.md` first.

For a new timeline person, or after moving history over from elsewhere.

1. **Calendar:** list the person's 1:1 series' events since the date (default: the page's `timeline-start`, else the first 1:1 in the library) into a file: start, end, event ID, status, the original start of a moved event, who declined.
2. **Build:** `people_mgmt.py timeline build --person <page> --calendar <file> --since <date>`. Entries already there keep their snapshots and notes.
3. **Snapshots:** read the 1:1 record (and its markdown export for ticks) and, for each past occurrence the user wants covered, `people_mgmt.py timeline snapshot --person <page> --dump <record> --date <occurrence date> --checked <export>`.
4. **Report** the entries by status and any periods with no 1:1. Missing reasons are never guessed; offer `person-note` for what the user remembers.
