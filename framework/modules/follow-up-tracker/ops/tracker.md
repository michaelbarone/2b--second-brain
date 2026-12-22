---
name: tracker
kind: module-op
module: follow-up-tracker
load-before: Operation: tracker; showing or changing tracker items
commands:
  - {"name": "tracker", "args": "[show | edit ...]", "description": "Show your private tracker, or change an item: close, drop, reopen, reword, reprioritize, add"}
---

# Operation: tracker [show | edit ...]

Part of Follow-up Tracker: read `modules/follow-up-tracker/module.md` first.

Reads only the store and contacts no source.

- **show** (default): `tracker.py list` (filters by person, thread, type, priority, due soon, untouched), shown top priority first, then by thread, then by type; each item with its person, due date, age and source. Looks-done items show their evidence.
- **edit,** one change at a time, confirmed briefly:
  - close, drop or reopen: `tracker.py close <id> --status done | dropped | open --by-user`, only on the user's word. For an item from a reminder, offer to mark the reminder done in its tool when the result says `offer-close-in-source`, and do it only on a yes.
  - reword, change person, due date, priority, horizon, type or thread: `tracker.py edit <id> --set field=value`.
  - add a note: `tracker.py note <id> --text <text>`.
  - add an item: `tracker.py add --file <item>` with the user as its source ("added in chat", today).
  - promote a `todo` to a `Projects/` card: `tracker.py promote <id>`, create the card through core Projects, then `promote <id> --card <page>`.
- A request to post an item anywhere (a message, a document, a ticket) is an outward action: show it and confirm first.
