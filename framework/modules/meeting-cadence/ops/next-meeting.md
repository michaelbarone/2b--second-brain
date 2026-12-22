---
name: next-meeting
kind: module-op
module: meeting-cadence
load-before: Operation: next-meeting
commands:
  - {"name": "next-meeting", "args": "", "description": "Quick check just before the next meeting: the record as it is now, overlapping topics, the briefing"}
---

# Operation: next-meeting

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first, then the meeting's type file.

Runs on its trigger (`rhythm.check-minutes` before each series meeting) or on request. Writes nothing except overlap marks the user approves.

1. **Re-read the calendar** for the next series meeting (`cadence.py plan` for today); say if it moved or was cancelled.
2. **Re-read the record as it is now.** For types where both sides list topics, propose matching overlapping topics with the same number on both sides; write the numbers only on a yes (`shared_doc.py next`; the other person's topics may take only these numbers).
3. **Show the saved briefing** (`cadence.py briefing show`), refreshed with anything new in the record or messages since the prep, and the open tracker items for the people in the meeting.
4. Save the refreshed briefing (`briefing save`) and record the run (`run record --kind check`).
