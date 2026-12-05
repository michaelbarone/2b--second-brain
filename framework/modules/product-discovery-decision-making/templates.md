---
name: product-discovery-decision-making-templates
kind: module-reference
module: product-discovery-decision-making
load-before: creating any Product Discovery / Decision-Making page, or scaffolding the module
---

# Product Discovery / Decision-Making: page templates

Part of Product Discovery / Decision-Making: read `modules/product-discovery-decision-making/module.md` first.

## Scaffolded pages

- `Opportunities/_Template.md`: the Opportunity template below.
- `Outputs/Product Discovery/_Template.md`: the Decision memo template below.

Projection workbooks under `Outputs/Product Discovery/` come from the Projections module's `build-projection`, not from a template here.

### Opportunity: `Opportunities/_Template.md`

One page per outcome, laid out as an Opportunity Solution Tree. `market-size` is filled during mapping, before scoring.

```markdown
---
type: opportunity
created:
updated:
tags: [type/opportunity, status/active]
aliases: []
market-size:     # rough SOM estimate (not TAM), with its source
---

# <Outcome>

## Outcome

<The outcome being pursued, and why it matters.>

## Opportunity Solution Tree

- **Opportunity:** <customer need or pain> [[S - <Summary>]]
  - **Solution:** <idea that addresses it>
    - **Assumption test:** <what must be true, and how it gets tested>

## Switching evidence

- <Why a customer chose, switched to, or switched away from something.> [[S - <Summary>]]

## Scores

Written by `score-idea`. Every input cites its evidence; `market-size` is shown alongside, never multiplied in.

| Opportunity or solution | Method | Reach | Impact | Confidence | Effort | Score | Date |
|---|---|---|---|---|---|---|---|
```

`Method` is RICE when reach data exists, otherwise ICE (Reach left empty). An Effort input may cite a launch projection's setup-phase cost and duration, with its `revision`.

### Decision memo: `Outputs/Product Discovery/_Template.md`

The decision-memo skeleton `Operation: draft` fills when targeting this module's Outputs path.

```markdown
---
type: decision-memo
created:
updated:
tags: [type/decision-memo, status/active]
aliases: []
---

# <Decision>

## Opportunity

<The opportunity or solution being decided on.> [[<Opportunity page>]]

## Evidence

- <Claim.> [[S - <Summary>]]

## Options considered

- <Option>: <for and against, cited>

## Recommendation

<Pursue, pause or drop, and why.>

## Score

<The `score-idea` result, its inputs and their evidence, with the opportunity's `market-size` (SOM) as context.>
```
