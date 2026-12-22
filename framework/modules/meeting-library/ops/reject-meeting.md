---
name: reject-meeting
kind: module-op
module: meeting-library
load-before: Operation: reject-meeting
commands:
  - {"name": "reject-meeting", "args": "<meeting>", "description": "Reject a recording or notes matched to the wrong meeting, so it is never matched again"}
---

# Operation: reject-meeting <meeting>

Part of Meeting Library: read `modules/meeting-library/module.md` first.

For a recording or notes that turned out to belong to a different meeting (a group call at the same time as a 1:1, a reused calendar slot).

1. Show the meeting (`library.py show <meeting>`) and what makes it wrong, and ask for a one-line reason.
2. On the user's yes, run `library.py reject <meeting> --reason <text>`. It deletes the copied files and any summary, keeps `meeting.json` as `rejected` with the reason, and records the event and item IDs so `match` never pairs them again.
3. If the material belongs to another meeting the library keeps, offer to add it there (`library.py add`) on a second yes.
4. If outputs used the meeting (`used-by`), list them for review.
