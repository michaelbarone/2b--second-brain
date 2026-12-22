---
name: person-remove
kind: module-op
module: professional-base
load-before: Operation: person-remove
commands:
  - {"name": "person-remove", "args": "<person> [date]", "description": "Mark someone as no longer active (left, moved on); keeps their page and history"}
---

# Operation: person-remove \<person\> \[date\]

Part of Professional Base: read `modules/professional-base/module.md` first.

The leaver flow, for someone who left the organization, or who no longer works with the user. It takes the person out of active use and **never deletes their page** or anything that links to it.

1. **Find the page** by name or identifier (`people.py resolve`). The date is today unless the user gives one.
2. **Preview, then write on a yes:**
   - `person-status: former`, and `departed: <date>` only if `departed` is empty; an existing date is never overwritten.
   - For each manager who lists them in `reports`, move them to that manager's `previous-reports`; on their page, move `manager` to `previous-managers`. Use `people.py link --remove`, which changes both sides.
   - Their own `reports`: ask who each now reports to, and offer `person-add` style links for the new manager. Unanswered ones are left as they are and listed.
3. **Other modules' steps.** Run the `person-remove` hooks of enabled modules, in module-index order: for example closing a meeting series, freezing a private timeline, noting a shared document's handover, handing off open follow-ups. Each shows its own preview.
4. **Offer `archive`** for the page; keeping it in `Contacts/` is fine.
5. **Report** in the Chat output layout.

Without Python: edit both sides of each relationship by hand and say the check didn't run.
