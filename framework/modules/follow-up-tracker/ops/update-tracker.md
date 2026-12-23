---
name: update-tracker
kind: module-op
module: follow-up-tracker
load-before: Operation: update-tracker
commands:
  - {"name": "update-tracker", "args": "", "description": "Update your private tracker from meetings, chat, reminders and watched documents, and check what's been handled"}
---

# Operation: update-tracker

Part of Follow-up Tracker: read `modules/follow-up-tracker/module.md` first.

On request ("update my tracker"), in the daily rhythm, or after a wrap. Unattended, it runs the same way and the report waits in `Routines/Pending.md` with a minimal notification.

1. **Start:** `tracker.py run start`. It gives the window (since the last complete run's start; `first-run-days` back on the first run) and resumes or redoes a run that stopped partway, over the same window.
2. **Health and access:** check each source the run reads (`core/ops/sources.md`). With the user present, ask before continuing with less; unattended, carry on and say what was missing.
3. **Wrap Review** (Meeting Cadence enabled): clean it first, as `wrap-meetings` does (`cadence.py review clean`).
4. **Meetings:** `sync-meetings`, then each library meeting in the window not yet processed by the tracker (`library.py query --since <from>`, and its processed markers): read its summary (the transcript only where a line is too thin). The user's own tasks become `todo`; tasks handed out and needed back, `waiting`; open questions and points for the user, `raise` or `aware`. Owners only when clear; otherwise `aware` with "unclear who". Meetings of a Cadence series whose wrap already proposed items are left to Wrap Review. Mark each with `library.py used <meeting> --by Work/Tracker/items.json --mark tracker`.
5. **Chat:** from each source's cursor (`tracker.py cursor get`): direct and group messages, mentions (direct asks, decisions, deadlines, escalations, waiting questions; not FYI copies), threads the user is in, and `watched` channels with their `look-for` criteria. Bots and automation skipped. Keep each message's link. Count mentions per channel (`mentions add`, counts only). After a source is scanned completely, `cursor set` it. **Searching by day:** a chat search that filters by date usually works in the chat tool's own timezone and leaves out the day it's given, so search from the day before the cursor's date (in that timezone) and drop anything at or before the cursor's exact time; never move the day forward to narrow a search, which loses messages from the cursor's own day.
6. **Reminders:** the user's messages to themself (`reminders.source`) become `raise` items, matched to a person by name, nickname and the contact page's aliases, asking when not fully sure. A reminder source that couldn't be read is named in the report, never assumed empty.
7. **Watched documents:** read for candidate items at their priority, and as evidence for closing.
8. **Was anything handled?** For each open item (`tracker.py list`): a reply in its message thread, a ticket's status change or comment since the item changed, or a meeting in this run that settled it. Clear evidence: `tracker.py looks-done <id> --evidence <what happened, cited> --link <url>`. Context that doesn't settle it: `note`.
9. **Add:** write the new items with `tracker.py add --file <items>` (each with its type, text, person, due date only when stated, thread, and sources with citation, link, date, visibility, source ID and series). Duplicates merge into notes on their own.
10. **Threads:** `threads suggest`; propose a thread for each group the user would recognize.
11. **Finish:** `tracker.py run finish --complete` only when every step completed; otherwise `run finish --note <what stopped>`, and the next run redoes the window.
12. **Report** (`tracker.py report`) in Professional Base's Chat output layout, opened by saying every change applies to the local, private tracker only:
    1. **New this run,** by type, each with its source.
    2. **Looks done, confirm to close:** for each, what it was and why it was opened, what happened since, the evidence (cited), and anything the evidence doesn't cover, with an offer to reword the item to just that. Never an ID alone.
    3. **Still open:** top and high priority; past due and due soon; untouched for `untouched-days`, as a prompt to reprioritize, reword or drop. Each with its age.
    4. **Watched-source coverage:** messages and items per source, and any scan that didn't complete.
    5. **Suggested sources** (`mentions recommend`), with counts, added only on a yes through `Operation: config sources`.
    6. **Not covered:** meetings without a recording or summary, unreachable sources, reminders that couldn't be read.
