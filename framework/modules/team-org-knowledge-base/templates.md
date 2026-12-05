---
name: team-org-knowledge-base-templates
kind: module-reference
module: team-org-knowledge-base
load-before: creating any Team / Org Knowledge Base page, or scaffolding the module
---

# Team / Org Knowledge Base: page templates

Part of Team / Org Knowledge Base: read `modules/team-org-knowledge-base/module.md` first.

## Scaffolded pages

- `Decisions.md`: the Decisions starter page below.
- `People/_Template.md`: the Person template below.

Every page in this module carries an `authority` field: `source-of-truth`, `core`, `working` or `archive`.

### Decisions: `Decisions.md`

Append-only. Entries are never edited; a correction is a new dated entry that supersedes the old one.

```markdown
---
type: decision
created: <today>
updated: <today>
tags: [type/decision, status/active]
aliases: []
authority: source-of-truth
---

# Decisions

Append-only decision log, newest last. Never edit an entry: a correction is a new dated entry that names the one it supersedes.

<!-- Entry format:
## <YYYY-MM-DD>: <Decision, short>

- **Decided:** <what was decided>
- **By:** [[<Person>]]
- **Why:** <the rationale, not just the outcome> [[S - <Summary>]]
- **Supersedes:** <[[Decisions#<YYYY-MM-DD>: <Earlier decision>]], or none>
-->
```

### Person: `People/_Template.md`

One page per team member or role. External people stay in `Wiki/Entities/`.

```markdown
---
type: person
created:
updated:
tags: [type/person, status/active]
aliases: []
authority:       # source-of-truth / core / working / archive
---

# <Name or role>

## Role

<What this person or role does, and for which team.>

## Onboarding

Optional: for a role or team page. Link into Concepts and People pages rather than copying them.

### Learning and integration

- [[<Concept or Person>]]: <standing context to absorb>

### Contribution and collaboration

- <First contributions, and who to work with.>

### Autonomy and growth

- <What owning the role looks like.>

**Buddy or mentor:** [[<Person>]] (separate from manager check-ins)

## Related

- [[<Page>]]
```

A `core` or `source-of-truth` page notes its review version on the page (v1.1 for minor edits, v2.0 for structural changes). A note copied from an AI conversation adds the `contains-AI` tag.
