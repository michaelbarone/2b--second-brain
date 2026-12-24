---
name: meetings
kind: module-op
module: meeting-library
load-before: Operation: meetings; answering a question about what happened in meetings
commands:
  - {"name": "meetings", "args": "[question]", "description": "Ask what came up in meetings: by person, owner, series, project, words or dates, with citations"}
---

# Operation: meetings [question]

Part of Meeting Library: read `modules/meeting-library/module.md` first.

Answers questions such as "what came up in the last retro?", "what does Sam owe me?" or "what did we decide about the migration?" from the library, with citations.

1. **Sync first** if no sync has run this session (`sync-meetings`), unless the user says not to.
2. **Query:** turn the question into `library.py query` options: `--person` (items someone owns, is named in, or from their own 1:1s), `--owner` (tasks someone owns), `--series`, `--type`, `--project`, `--text`, `--since`, `--until`, or `--meeting` for one meeting. With no options, list recent meetings from `Meeting Index.md`.
3. **Audience:** an answer in chat is for the user alone, so no `--audience`. When the answer goes into something others will see, pass that output's audience; the script returns only what it may hold.
4. **Answer** from the results' text, each point with its citation. Open a transcript (`library.py show <meeting> --files`) only when the summary doesn't settle the question, and say so. Items marked `from-1on1-of` are said to come from that person's 1:1.
5. **Record use:** when the answer goes into a page that's kept, run `library.py used <meeting> --by <page>` for each meeting it drew on, so a later change to that meeting's sources lists the page for review.
