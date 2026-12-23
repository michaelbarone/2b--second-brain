---
name: person-history
kind: module-op
module: people-management
load-before: Operation: person-history
commands:
  - {"name": "person-history", "args": "<person>", "description": "A person's recent history: flags, then the last entries with their notes"}
---

# Operation: person-history \<person\>

Part of People Management: read `modules/people-management/module.md` first.

Before a 1:1, a skip-level or a conversation about someone, or for the user's own career record (their own page).

1. **Refresh** the timeline when the last build is older than a period: `people_mgmt.py timeline build --person <page> --calendar <file>` with the person's 1:1 series' calendar events since the last entry (start, end, event ID, status, original start for a moved event, who declined).
2. **Read** `people_mgmt.py history --person <page>` (the last `history-entries`, default 6).
3. **Show** in the Chat output layout: flags first, each with its evidence; then the entries newest first: date, 1:1 status, days since the last 1:1 held, goals with criteria met and open, open action items, the notes of that period, each cited. A missed period says only what's known.
4. Offer the next useful step: a summary, a note, upward points, or the record's link. Nothing is written.
