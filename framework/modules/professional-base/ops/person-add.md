---
name: person-add
kind: module-op
module: professional-base
load-before: Operation: person-add
commands:
  - {"name": "person-add", "args": "<name> [identifiers]", "description": "Add someone you work with: their page, identifiers, roles and relationships, then other modules' joiner steps"}
---

# Operation: person-add \<name\> \[identifiers\]

Part of Professional Base: read `modules/professional-base/module.md` and `modules/professional-base/templates.md` first.

The joiner flow, for someone new at work or new to the user: a new team member, manager, peer or stakeholder. Also used to complete a contact page that already exists.

1. **Find or create the page.** Run `people.py resolve` for each identifier given. If one already belongs to a page, use that page and say so. Otherwise look for a `Contacts/` page with the name. With no page, create one from `Contacts/_Template.md` (with this module's fields), named as Personal CRM says.
2. **Identifiers.** Put identifiers the user gave, or that were read from a source such as a calendar invite or directory, in `ids`. Put any the agent inferred (a chat username guessed from the email) in `ids-unverified` and ask the user to confirm them.
3. **Ask for what's missing, in one batch:** roles (from the settings' `roles`, offering the example roles when none are set), manager, reports, teams and projects, timezone and working hours only if they differ from the role or organization, and known time off. Skipped answers stay empty.
4. **Preview and write.** Show the page's new fields and every two-way link as one preview. On the user's yes, write the page, then each link with `people.py link`, which sets both sides (for example the new person's `manager` and the manager's `reports`).
5. **Other modules' steps.** Run the `person-add` hooks of enabled modules, in module-index order (for example Meeting Cadence offers to set up the 1:1 series and shared document). Each asks its own questions.
6. **Report** in the Chat output layout: what was written, what's waiting for confirmation, and what other modules set up.

Without Python: create and fill the page by hand, set both sides of each link by hand, and say the identifier and link checks didn't run.
