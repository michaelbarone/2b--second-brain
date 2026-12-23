---
name: upward-points
kind: module-op
module: people-management
load-before: Operation: upward-points
commands:
  - {"name": "upward-points", "args": "[series]", "description": "Talking points about your people for your own 1:1 or a standing group"}
---

# Operation: upward-points \[series\]

Part of People Management: read `modules/people-management/module.md` first.

For the user's own 1:1 with their manager, or a standing group, usually from that meeting's prep.

1. **Read** `people_mgmt.py upward [--since <date>]` (default: the last occurrence of the series, else two weeks) and, with Follow-up Tracker, `tracker.py list --type raise`.
2. **Draft** short points per person: flags worth raising, wins worth recognizing, concerns and raise-up notes, each cited. A point marked `sensitive` came from a 1:1: it's raised only in the user's own words, never quoted or attributed, and only if the user picks it.
3. Standing-group material follows its visibility (`contained:<group>`): it reaches the user's manager only through the user, labelled as group context.
4. Nothing is sent or written to a shared record; the user picks what to take into the meeting.
