---
name: opportunity-cost-options-comparison-templates
kind: module-reference
module: opportunity-cost-options-comparison
load-before: creating any Opportunity Cost / Options Comparison page, or scaffolding the module
---

# Opportunity Cost / Options Comparison: page templates

Part of Opportunity Cost / Options Comparison: read `modules/opportunity-cost-options-comparison/module.md` first.

## Scaffolded pages

- `Options/_Template.md`: Options comparison, below.
- `Outputs/Opportunity Cost Options Comparison/_Template.md`: Options-comparison memo, below.

Per-option projections are `Projections/` pages from the Projections base's template.

## Templates

### Options comparison: `Options/_Template.md`

One page per decision. `Operation: compare-options` fills the sections in order. The page isn't complete without a regret-check answer, and `defer-gate-result: defer` needs a `target-date`.

```markdown
---
type: options-comparison
created:
updated:
tags: [type/options-comparison, status/active]
aliases: []
status:
musts: []
criteria: []
weights: []
defer-gate-result:  # defer, or the decision to commit now
target-date:        # required when defer-gate-result is defer: when to revisit
---

# <Decision>

## Defer gate

<Must this be decided now, irrevocably, or can it be deferred, partly committed or scaled into? If deferring is viable and cheaper, the recommendation is to defer and the rest doesn't run.>

## Musts and wants

| Option | <Must> | <Must> | Result |
|---|---|---|---|
| <Option> | pass / fail | | kept / eliminated |

## Projections

- <Option>: [[<Projection>]] (r<N>)

## Weighted matrix

Baseline: <reference option>

| Criterion | Weight | <Option> | <Option> |
|---|---|---|---|
| <Criterion> | | | |
| **Total** | | | |

## Foreclosed cost

| Option not chosen | Relative to | Explicit cost | Implicit cost |
|---|---|---|---|
| <Option> | <Chosen option> | | |

## Regret check

<Which option will I regret least, and why.>
```

### Options-comparison memo: `Outputs/Opportunity Cost Options Comparison/_Template.md`

The memo skeleton `Operation: draft` fills when targeting this flavor's Outputs path. A figure taken from a projection cites its `revision`.

```markdown
---
type: output
created:
updated:
tags: [type/output, status/active]
aliases: []
---

# <Decision>: options comparison

## Decision

<The decision, framed: what's being chosen between, and by when.>

## Defer gate result

## Options considered

- <Option>

## Musts and wants

## Weighted matrix

## Foreclosed cost

## Regret check

## Recommendation

<The recommended option, citing the comparison.> [[<Options page>]]

### Caveats

- <Open high-impact projection issue that could change the ranking.> [[<Projection>]]
```
