---
name: academic-paper-templates
kind: module-reference
module: academic-paper
load-before: creating any Academic Paper page, or scaffolding the module
---

# Academic Paper: page templates

Part of Academic Paper: read `modules/academic-paper/module.md` first.

## Scaffolded pages

- `Outputs/Academic Paper/_Template.md`: the Paper template below.

This module adds no page types of its own. Its other rules change core pages: every Concepts sentence carries a Summary link and a pinpoint link, and Summaries note methodology and limitations as well as findings.

### Paper: `Outputs/Academic Paper/_Template.md`

The paper/thesis skeleton `Operation: draft` fills when targeting this module's Outputs path. Citation rigor is strict: one claim per sentence, each with its Summary link and a pinpoint link to the exact location in the original.

```markdown
---
type: output
created:
updated:
tags: [type/output, status/active]
aliases: []
---

# <Title>

## Abstract

<Question, method, main finding and its limits, in a paragraph.>

## <Section>

<One claim per sentence.> [[S - <Summary>]] [[R - <Title>#^<block-id>]]

## References

- [[S - <Summary>]]: <author>, <published>, <title>
```

Repeat `## <Section>` as the paper needs (introduction, method, findings, discussion, conclusion, or the thesis's own chapters).
