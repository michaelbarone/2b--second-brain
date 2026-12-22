---
name: threads
kind: module-op
module: follow-up-tracker
load-before: Operation: threads; adding, parking, closing or tracing a thread
commands:
  - {"name": "threads", "args": "[list | add | park | close | show <id>]", "description": "Long-running topics: list, add, park, close, or show one thread's timeline"}
---

# Operation: threads [list | add | park | close | show <id>]

Part of Follow-up Tracker: read `modules/follow-up-tracker/module.md` first.

- **list** (default): `tracker.py threads list`, by state, each with its summary, open items and last note. Threads from another context than the one being discussed show their titles only in the user's private views.
- **add:** propose the title, summary, visibility (the material's own: a standing group's thread stays `contained:<group>`, with the group's prefix), documents and the items to tag; on a yes, `threads add --file <thread>` and `edit <id> --set thread=<thread id>` for each item.
- **park:** `threads status --id <id> --to parked`; **reactivate:** `--to active`.
- **close:** only on the user's word: `threads status --id <id> --to closed --by-user`. Offer to close or retag its open items first.
- **show <id> (the timeline):** `threads show --id <id>`, plus the library meetings that discuss it (`library.py query --text <its key words>`) and, with Meeting Cadence, the occurrences whose questions or notes are tagged with it: one dated timeline with citations, useful before goal and review conversations.
- **notes** come from wraps (approved `thread-note` proposals) and update runs: `threads note --id <id> --text <text> [--summary <new summary>]`.
