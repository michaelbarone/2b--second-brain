---
name: person-review
kind: module-op
module: professional-base
load-before: Operation: person-review
commands:
  - {"name": "person-review", "args": "", "description": "Review who you work with: joiners, leavers, role and manager changes, and unconfirmed identifiers"}
---

# Operation: person-review

Part of Professional Base: read `modules/professional-base/module.md` first.

A short review of what changed in the people the user works with, recommended monthly. Offer once to schedule it as a `Routines/` job (`Operation: schedule add`); when it runs unattended it only prepares the questions, queued in `Routines/Pending.md`.

1. **Check:** run `people.py check` and `people.py index`. Note one-sided relationships, links to missing pages, duplicate identifiers, unknown roles and unverified identifiers.
2. **Ask what changed** since the last review (the date of the last `person-review` line in `Wiki/Log.md`), in one batch: anyone who joined, left, changed role, manager or team, or whose hours or timezone changed. Where a registered source can show this (an organization directory, a calendar), read it first and propose the changes it shows, citing it.
3. **Confirm identifiers:** list each `ids-unverified` entry with where it came from; move the confirmed ones to `ids` and drop the rejected ones.
4. **Act:** start `person-add` for each joiner and `person-remove` for each leaver; make the other changes through one preview and write them on a yes (links with `people.py link`).
5. **Fix what the check found,** one item at a time, on a yes.
6. **Log** one line in `Wiki/Log.md` (`person-review: <what changed>`), and report in the Chat output layout.
