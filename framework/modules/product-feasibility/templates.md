---
name: product-feasibility-templates
kind: module-reference
module: product-feasibility
load-before: creating any Product Feasibility page, or scaffolding the module
---

# Product Feasibility: page templates

Part of Product Feasibility: read `modules/product-feasibility/module.md` first.

## Scaffolded pages

- `Feasibility/_Template.md`: the Feasibility spike template below.
- `Outputs/Product Feasibility/_Template.md`: the Feasibility memo template below.

### Feasibility spike: `Feasibility/_Template.md`

One page per spike, created by `Operation: run-spike`: one narrow question against one dimension.

```markdown
---
type: feasibility-spike
created:
updated:
tags: [type/feasibility-spike, status/active]
aliases: []
initiative:      # optional: [[Project or Opportunity page]] this spike serves
question:
dimension:       # technical / operational / scheduling
status:          # open / resolved
time-boxed-hours:
verdict:         # feasible / not feasible / feasible with caveats / invest more time
---

# <Question>

## Question

<One narrow, answerable question.> Level: <PoC (can this be built at all) / Prototype (how would it work)>.

## Prior spikes

Optional: only when `initiative` already has spikes linked to it.

- [[<Spike>]]: <its question> → <its verdict>

## Investigation

<What was checked within the time box, each finding cited.> [[S - <Summary>]]

- Sub-checks: <Technical: Control, Information / Operational: Efficiency, Service, where they apply>

## Outcome

<The verdict and why. A spike that hit its time box without a clear verdict records "invest more time" here.>
```

### Feasibility memo: `Outputs/Product Feasibility/_Template.md`

The feasibility-memo skeleton `Operation: draft` fills when targeting this module's Outputs path. For an initiative, it gathers every `Feasibility/` page sharing that `initiative` link.

```markdown
---
type: feasibility-memo
created:
updated:
tags: [type/feasibility-memo, status/active]
aliases: []
---

# <Initiative or question>

## Question

<What's being assessed, and for which initiative.> [[<Initiative page>]]

## Dimensions assessed

- Technical:
- Operational:
- Scheduling (secondary):

## Spike results

### Technical

- [[<Spike>]]: <verdict>, <one-line finding>

### Operational

- [[<Spike>]]: <verdict>, <one-line finding>

### Scheduling

- [[<Spike>]]: <verdict>, <one-line finding>

## Overall verdict

<Feasible / not feasible / feasible with caveats. A dimension with no completed spike stays unassessed, never feasible.>

## Risks

- <Named risk.> [[<Spike>]]
```
