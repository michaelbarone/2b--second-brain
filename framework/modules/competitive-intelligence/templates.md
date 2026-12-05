---
name: competitive-intelligence-templates
kind: module-reference
module: competitive-intelligence
load-before: creating any Competitive Intelligence page, or scaffolding the module
---

# Competitive Intelligence: page templates

Part of Competitive Intelligence: read `modules/competitive-intelligence/module.md` first.

## Scaffolded pages

- `Outputs/Competitive Intelligence/_Template.md`: Comparison, below.
- No new file for Entities: the fields below are added to the core `Wiki/Entities/_Template.md`.

## Entity fields

Added to Entity frontmatter, after `kind`:

```markdown
last-updated-by-source:  # [[S - <Summary>]] that last touched this entity's facts
company:                 # [[<Company>]], for a product or other entity a company owns
```

## Templates

### Comparison: `Outputs/Competitive Intelligence/_Template.md`

One page per comparison the user wants to track. `Operation: draft` fills it when targeting this flavor's Outputs path. Every competitive claim cites a source; speculation about a competitor's intent is marked `unverified`.

```markdown
---
type: comparison
created:
updated:
tags: [type/comparison, status/active]
aliases: []
---

# <Entity A> vs <Entity B>

<What's compared, and why, in a sentence or two.>

## Comparison matrix

| Feature | Fact | Impact | Response |
|---|---|---|---|
| <Feature> | <What's true of each, cited.> [[S - <Summary>]] | <What it means for our position.> | <What to do about it, if anything.> |

## Market-move timeline

- <YYYY-MM-DD>: [[<Entity>]] <move>. [[S - <Summary>]]
  - Fact: <what happened>
  - Impact: <what it means for our position>
  - Response: <what to do about it, if anything>

## Needs verification

- <Claim to confirm from a primary source or a person.> [[S - <Summary>]]
```
