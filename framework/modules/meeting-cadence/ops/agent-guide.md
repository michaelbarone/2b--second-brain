---
name: agent-guide
kind: module-op
module: meeting-cadence
load-before: Operation: agent-guide
commands:
  - {"name": "agent-guide", "args": "[sync | status]", "description": "Keep the agent guide in each 1:1 document you lead up to date"}
---

# Operation: agent-guide [sync | status]

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

Each shared 1:1 document the user leads ends with an **Agent guide** section: versioned instructions for the other person's own AI agent, saying what it may update (their topics, goal progress and status, their own action items, notes marked as from their agent) and what it must never touch (the user's topics, the work review, the goal tracker, structure, markers, past occurrences). Never added to a document someone else owns.

- **status** (default): for each active `1on1-user-leads` series with a shared record, read the document and run `shared_doc.py guide <dump> --version <v> --content <file>` with the text from `cadence.py guide --out <file>`; list each as current, outdated, missing or newer. Nothing is written.
- **sync:** the same, and for each outdated or missing one show the change and, on the user's yes, make the call `shared_doc.py guide` returns (read again and repeat until done). The guide is also synced, on a yes, the next time prep touches a document.
