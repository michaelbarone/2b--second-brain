---
name: professional-base-role-changes
kind: module-reference
module: professional-base
load-before: Operation: prep-meetings for a 1:1 the user leads, when roles are set up
---

# Professional Base: role changes in 1:1 prep (hook)

Part of Professional Base: read `modules/professional-base/module.md` first.

## prep-meetings

For a 1:1 the user leads, after the occurrence is ready:

1. **Changes since the last prep:** run `roles.py changes --person <page> --since <D>`, where D is the date of this series' last prep run (`cadence.py run last --series K`, its `prep` entry), so a change made after that prep still reaches the next one. With no earlier prep (a first occurrence), skip this: the first 1:1 goes through the roles anyway. Nothing returned: nothing to add.
   Leave out any line already in the record's topics (carried, or raised by a same-day prep), since D itself counts.
2. **Topic lines:** propose each returned "Role change" line for the user's topics in the new occurrence, written with `shared_doc.py next` on the user's yes, like any write to the record. In a local record the same lines go in the user's topics section.
3. **Carried until covered:** the wrap's topic sorting carries a role-change topic that wasn't covered, like any other topic. Once it's covered, it drops. No acknowledgement is recorded: the framework keeps the user's context, and any official sign-off happens in the company's own systems.
4. **Briefing:** list the changes in the briefing's "Changed since you last saw this" list when the briefing is shown again.

Not for team ceremonies, and never written to a document the user doesn't own: for a 1:1 the other person leads, the lines go only in the user's private briefing.
