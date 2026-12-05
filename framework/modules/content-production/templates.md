---
name: content-production-templates
kind: module-reference
module: content-production
load-before: creating any Content Production page, or scaffolding the module
---

# Content Production: page templates

Part of Content Production: read `modules/content-production/module.md` first.

## Scaffolded pages

- `Content/Content Board.md`: the Content Board starter page below.
- `Content/_Template.md`: the Content template below.
- `Sponsors/_Template.md`: the Sponsor template below.
- `External Sources/_Template.md`: the External source template below.

`Armory/` is created empty: the module gives its pages no type or fields.

**Not scaffolded:** the self-node Entity, `Wiki/Entities/<Producer>.md`, is created once the vault's producer is named. Its template is below.

### Content Board: `Content/Content Board.md`

```markdown
---
kanban-plugin: board
type: board
created: <today>
updated: <today>
tags: [type/board]
aliases: []
---

## Idea



## On Deck



## Research



## Scripting/Drafting



## Produced



## Packaging



## Published

**Complete**


%% kanban:settings
{"kanban-plugin":"board","list-collapse":[false,false,false,false,false,false,false]}
%%
```

Cards are list items under a column, linking the Content page: `- [ ] [[<Piece>]]`. A piece moves to Produced or Published only once the user confirms it happened.

### Content: `Content/_Template.md`

```markdown
---
type: content
created:
updated:
tags: [type/content, status/idea]
aliases: []
status:          # the board column it's in: idea / on-deck / research / scripting-drafting / produced / packaging / published
target-date:
sponsor:         # [[Sponsor]], if any
---

# <Piece>

## Sources

<Supporting sources, or the sourcing shortlist `new-topic` offered. Mark `under-resourced` if the wiki lacks enough.>

- [[S - <Summary>]]

## Key dates

- <YYYY-MM-DD>: <holiday, industry event or campaign that bears on this piece>

## Packaging and hooks

- <Suggested title, thumbnail or hook.>

## Topic velocity

<Other sources hitting this topic recently. Unverified unless backed by metrics.>

## Cheat sheet

- <Verified fact to work from.> [[S - <Summary>]]
```

### Sponsor: `Sponsors/_Template.md`

```markdown
---
type: sponsor
created:
updated:
tags: [type/sponsor, status/active]
aliases: []
---

# <Sponsor>

## Contacts

- <Name, role, contact details>

## Deliverables

| Deliverable | Content page | Required assets | Due date | Approval status |
|---|---|---|---|---|

Approval status changes to approved only on the user's confirmation.

## Contract terms

- **Deliverables:**
- **Deadlines and revisions:**
- **Payment terms:**
- **Content ownership and usage rights:**
- **Exclusivity:**
- **Confidentiality:**
- **Termination grounds:**
```

### External source: `External Sources/_Template.md`

Named `EXT - <Creator> - <Title>.md`. Treated like `Raw/`: never edited after creation.

```markdown
---
type: source
created:
updated:
tags: [type/source, status/active]
aliases: []
source-type:     # video / article / podcast / other
source-url:
author:          # [[Creator]] Entity page
published:       # YYYY-MM-DD
---

# EXT - <Creator> - <Title>

<The item's full text or transcript, unedited, with timestamps for video or audio.>
```

### Self-node Entity: `Wiki/Entities/<Producer>.md`

The core Entity page plus the sections `new-topic`, `prep-piece` and `analyze-performance` read and write.

```markdown
---
type: entity
created: <today>
updated: <today>
tags: [type/entity, status/active]
aliases: []
kind:            # person / organization
---

# <Producer>

<Who this is: the vault's own producer.>

## Content

- [[<Piece>]]

## Covered topics

- <Topic>: [[<Piece>]]

Never trimmed. An archived topic stays, marked *(archived)*; a deleted one becomes plain text with a (deleted <date>) note.

## Performance

- <Metric>: <value>, <date>. [[S - <Summary>]]

## Timeline

- <YYYY-MM-DD>: <what changed>.
```
