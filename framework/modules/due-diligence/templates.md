---
name: due-diligence-templates
kind: module-reference
module: due-diligence
load-before: creating any Due Diligence page, or scaffolding the module
---

# Due Diligence: page templates

Part of Due Diligence: read `modules/due-diligence/module.md` first.

## Scaffolded pages

- `Diligence/_Template.md`: Diligence item, below.
- `Raw/_Financial Document Template.md`: Financial document, below.
- `Outputs/Due Diligence/_Template.md`: Diligence memo, below.

The financial model is a `Projections/` page from the Projections base's template; this module adds no template for it.

## Templates

### Diligence item: `Diligence/_Template.md`

Created by `Operation: raise-issue`; answered by `Operation: resolve-issue`. A `severity: critical` item is never `resolved` without a cited answer.

```markdown
---
type: diligence-item
created:
updated:
tags: [type/diligence-item, status/active]
aliases: []
category:        # financial / legal / operational / hr / technology / commercial / environmental / regulatory
status: open     # open / answered / blocking / resolved
severity:        # informational / watch / elevated / critical
owner:
opportunity:     # optional: [[<Project or Opportunity>]]
source-docs: []  # [[R - <Title>]] that raised or answer the item
---

# <Question>

## Question

<What needs answering, and why it matters to the opportunity.>

## Answer

<The answer, citing the source document or claim that gives it.> [[R - <Title>]]
```

### Financial document: `Raw/_Financial Document Template.md`

For financial-statement, business-plan and spreadsheet sources. `document-type` and `period` are required when the source is ingested for a diligence effort (an `opportunity` link present), optional otherwise. With Research's `research-sources: raw`, its source fields are added here too.

```markdown
---
type: source
created:
updated:
tags: [type/source, status/active]
aliases: []
source-type:
source-url:
author:
published:       # YYYY-MM-DD
document-type:   # financial-statement / business-plan / cap-table / pro-forma / other
period:          # the reporting period the document covers
opportunity:     # [[<Project or Opportunity>]], when ingested for a diligence effort
---

# R - <Title>

**Original:** [[<file in Assets/>]]   (spreadsheets and other non-markdown originals)

## Key figures

- <Figure, with its period and where it appears in the original.>

<The source's full text, unedited. Never edited after creation.>
```

### Diligence memo: `Outputs/Due Diligence/_Template.md`

The memo / risk register skeleton `Operation: draft` fills when targeting this flavor's Outputs path.

```markdown
---
type: diligence-memo
created:
updated:
tags: [type/diligence-memo, status/active]
aliases: []
---

# <Opportunity>: due-diligence memo

## Open items

| Item | Category | Severity | Status | Owner |
|---|---|---|---|---|
| [[<Diligence item>]] | | | | |

## Resolved items

| Item | Category | Severity | Answer | Citation |
|---|---|---|---|---|
| [[<Diligence item>]] | | | | [[R - <Title>]] |

## Outstanding blockers

- [[<Diligence item>]]: <why it blocks>

## Overall read

<Whether the opportunity's underlying facts can be trusted, and on what basis.>
```
