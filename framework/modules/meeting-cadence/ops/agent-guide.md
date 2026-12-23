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

Each shared 1:1 document the user leads ends with an **Agent guide** section (version 2): versioned instructions for the other person's own AI agent. It says how the document is laid out; which occurrence to use, and never to create one; what their agent may update, only when asked (their topics, goal progress, status and new goal blocks, ticking a met criterion, their own action items, notes starting "🤖 From <name>'s agent (before or after the 1:1, <date>)"); the goal format, with success criteria never added, reworded or removed by their agent; to tick rather than type `[x]`; what it must never change (the user's topics, the work review, the goal tracker, sections and headings, the guide, the generated markers, past occurrences except ticking an item, anyone else's lines); what doesn't belong in the document (secrets, customer personal data, private messages, other people's private details); how to change it (read fresh, insert rather than replace, show the exact text first, report after with a link); and useful requests. Never added to a document someone else owns.

- **status** (default): for each active `1on1-user-leads` series with a shared record, read the document and run `shared_doc.py guide <dump> --version <v> --content <file>` with the text from `cadence.py guide --out <file>`; list each as current, outdated, missing or newer. Nothing is written.
- **sync:** the same, and for each outdated or missing one show the change and, on the user's yes, make the call `shared_doc.py guide` returns (read again and repeat until done). The guide is also synced, on a yes, the next time prep touches a document.
