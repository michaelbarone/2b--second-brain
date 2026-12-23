---
name: person-note
kind: module-op
module: people-management
load-before: Operation: person-note
commands:
  - {"name": "person-note", "args": "<person> <note>", "description": "Add a note to someone's timeline: facts directly, judgments on your yes"}
---

# Operation: person-note \<person\> \<note\>

Part of People Management: read `modules/people-management/module.md` first.

1. **Kind:** a fact (`reschedule`, `time-off`) or a judgment (`observation`, `win`, `concern`, `feedback`, `raise-up`, `context`, `goal`). Ask when it isn't clear.
2. **Source:** where it came from (a meeting citation, a message link, "said to me directly"), and any goal IDs it relates to. The person's own words are marked `--as-written`.
3. **Write:** a fact with `people_mgmt.py note add --person <page> --kind <kind> --text <text> --source <source> [--citation C] [--date D]`. A judgment is shown first and written with `--approved` only on the user's yes. Notes from wraps arrive as `person-note` proposals in Wrap Review and are applied the same way.
4. Never a note about someone who isn't a timeline person, and never one gathered for its own sake.
