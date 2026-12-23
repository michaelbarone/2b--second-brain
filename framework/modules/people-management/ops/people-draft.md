---
name: people-draft
kind: module-op
module: people-management
load-before: Operation: people-draft
commands:
  - {"name": "people-draft", "args": "<feedback | development-plan> <person>", "description": "Draft written feedback or a development plan from what's on record"}
---

# Operation: people-draft \<feedback | development-plan\> \<person\>

Part of People Management: read `modules/people-management/module.md` first.

The framework drafts feedback and development plans; it doesn't write reviews (use `review-prep`).

1. **Gather:** `people_mgmt.py history` and `summary` for the person, the notes that bear on it, the 1:1 record's goals (`people_mgmt.py goals --person <page> --dump <record>`, with their private `ladder-criteria`), and the library meetings it refers to. Nothing from memory.
2. **Structure:** the company's template or ladder first (read live, cited); otherwise Professional Base's `guidance.md` (feedback: situation, behavior, impact; development plan: goals tied to the ladder, the 70-20-10 mix, support, check-ins).
3. **Draft** in chat, every claim cited; manager-only notes kept separate from what the person would see. Offer to save it privately (`Work/People/<person>/`, dated); never sent or shared without the user's yes for that action.
4. For the user's own development plan, point it at their page and their manager's 1:1 record.
