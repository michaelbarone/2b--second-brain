---
name: personal-crm-relationships-templates
kind: module-reference
module: personal-crm-relationships
load-before: creating any Personal CRM / Relationships page, or scaffolding the module
---

# Personal CRM / Relationships: page templates

Part of Personal CRM / Relationships: read `modules/personal-crm-relationships/module.md` first.

## Scaffolded pages

- `Contacts/_Template.md`: Contact, below. Its `## Interaction log` section is kept only with `crm-log: per-contact` (the default).
- `Interactions/_Template.md`: Interaction, below (only with `crm-log: interactions-folder`).

## Templates

### Contact: `Contacts/_Template.md`

One page per person. Interaction log entries are append-only, never edited.

```markdown
---
type: contact
created:
updated:
tags: [type/contact, status/active]
aliases: []
relationship:
last-contact:    # YYYY-MM-DD
cadence:         # how often to check in
strength:        # cold / warm / hot / close
bridges: []      # optional: which of the user's other clusters this contact connects to
---

# <Name>

<Who this is and how the user knows them.>

## Interaction log

- <YYYY-MM-DD>: <what happened>

## Follow-ups

- [ ] <Follow-up, and what prompted it>
```

With `crm-log: interactions-folder`, leave out `## Interaction log`: interactions are pages in `Interactions/`, and `last-contact` is kept in step with the newest one that links this contact.

### Interaction: `Interactions/_Template.md`

Only with `crm-log: interactions-folder`. One page per interaction event, linking every contact involved.

```markdown
---
type: interaction
created:
updated:
tags: [type/interaction, status/done]
aliases: []
date:            # YYYY-MM-DD
people: []       # [[<Contact>]] for every contact involved
method:
summary:
follow-up:
---

# <Interaction>

<Notes on the interaction.>
```
