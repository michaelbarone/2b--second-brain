---
name: personal-crm-relationships-templates
kind: module-reference
module: personal-crm-relationships
load-before: creating any Personal CRM / Relationships page, or scaffolding the module
---

# Personal CRM / Relationships: page templates

Part of Personal CRM / Relationships: read `modules/personal-crm-relationships/module.md` first.

## Scaffolded pages

- `Contacts/_Template.md`: **Contact (per-contact)** with `crm-log: per-contact` (the default), or **Contact (interactions-folder)** with `crm-log: interactions-folder`.
- `Interactions/_Template.md`: Interaction, below (only with `crm-log: interactions-folder`).

## Templates

### Contact (per-contact): `Contacts/_Template.md`

One page per person, named by the person's name; if two contacts share a name, add what tells them apart (`Sam Lee (Acme)`). Interaction log entries are append-only, never edited.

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

### Contact (interactions-folder): `Contacts/_Template.md`

With `crm-log: interactions-folder`: interactions are pages in `Interactions/`, and `last-contact` is kept in step with the newest one that links this contact.

```markdown
---
type: contact
created:
updated:
tags: [type/contact, status/active]
aliases: []
relationship:
last-contact:    # YYYY-MM-DD, from the newest linked Interaction page
cadence:         # how often to check in
strength:        # cold / warm / hot / close
bridges: []      # optional: which of the user's other clusters this contact connects to
---

# <Name>

<Who this is and how the user knows them.>

## Follow-ups

- [ ] <Follow-up, and what prompted it>
```

### Interaction: `Interactions/_Template.md`

Only with `crm-log: interactions-folder`. One page per interaction event, linking every contact involved, named `<YYYY-MM-DD> - <topic or main contact>` (add a short qualifier if that name is taken).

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

# <YYYY-MM-DD> - <topic or main contact>

<Notes on the interaction.>
```
