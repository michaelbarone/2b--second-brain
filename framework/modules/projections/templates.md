---
name: projections-templates
kind: module-reference
module: projections
load-before: creating any Projections page, or scaffolding the module
---

# Projections: page templates

Part of Projections: read `modules/projections/module.md` first.

## Scaffolded pages

Written when the module is enabled, with empty dates in `_Template.md` files and today's date in starter presets:

- `Projections/_Template.md` (projection page)
- `Projections/Presets/_Template.md` (preset page)
- Starter presets, per the `projection-presets` answer: `none` (the default) writes neither; `franchise` writes `Projections/Presets/Preset - Franchise.md`; `product-launch` writes `Projections/Presets/Preset - Product Launch.md`; `both` writes both.

`build-projection` fills the projection template; tables stay plain markdown so they render without any plugin. More presets are added by copying one.

## Page templates (`_Template.md`)

### Projection: `Projections/_Template.md`

```markdown
---
type: projection
created:
updated:
tags: [type/projection, status/active]
aliases: []
subject:             # [[page being projected]]
profile: generic     # generic, or the declaring flavor's profile name
preset:
period-start:
increment: month     # week / month / quarter / year
horizon: 12 months
scenarios: [low, base, high]
revision: 1
last-material-revision: 1
purpose: exploratory # exploratory / decision
decision-ready:      # yes / no, decision-grade only
status: draft        # draft / open-issues / current / superseded
open-issues: 0
high-impact-issues: 0
last-updated:
last-audited:
workbook:
board-card:
---

# Projection — <subject>

## Summary
(decision-grade only, when not ready) Not decision-ready: <reasons>
| Scenario | Break-even point | Break-even increment | Peak cash need | Horizon-end cumulative net |
|---|---|---|---|---|
Confidence: <n> of <m> assumptions sourced · <k> high-impact issues open · r<N> (last material r<M>)

## Parameters
Period start, increment, horizon, scenarios, profile, preset — as in frontmatter, plus any stated reason for non-defaults.

## Timeline phases
| Phase | Start increment | End increment | Notes |
|---|---|---|---|

## Assumptions
| ID | Line item | Bucket | Phase | Low | Base | High | Unit | Confidence | Source / basis | Affects | Changed in |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Period grid (base scenario)
| Line | Inc 1 | Inc 2 | … | Inc N |
|---|---|---|---|---|

## Open issues
| ID | Question | Kind | Affects | Impact | Next step | Status |
|---|---|---|---|---|---|---|

## Resolved issues
| ID | Question | Status | Answer | Citation |
|---|---|---|---|---|

## Dismissed audit findings

## Revision log
- r1 — <date> — built from <sources>; <n> issues raised.
- r<N> — <date> — trigger: <source / statement / issue / audit finding>; material: yes (snapshot [[<projection> r<N-1>]]) | no; …
```

### Preset: `Projections/Presets/_Template.md`

Copy it as `Projections/Presets/Preset - <Name>.md`.

```markdown
---
type: projection-preset
created:
updated:
tags: [type/projection-preset, status/active]
aliases: []
default-phases: [setup, ramp, steady state]
default-horizon: 12 months   # optional
---

# Preset - <Name>

Use for: <kind of business or deal>

## Line items
| ID | Line item | Bucket | Unit | Description | Typical source |
|---|---|---|---|---|---|
(Bucket: one-time / fixed / variable / revenue / parameter)

## Notes
Where figures usually come from, and anything to check against the horizon.
```

## Starter presets

Written in the preset format from the line items listed under Presets in `module.md`, only per the `projection-presets` answer. Leave a cell empty where the module gives no value.

### Franchise: `Projections/Presets/Preset - Franchise.md`

```markdown
---
type: projection-preset
created: <today>
updated: <today>
tags: [type/projection-preset, status/active]
aliases: []
default-phases: [setup, ramp, steady state]
default-horizon: 12 months
---

# Preset - Franchise

Use for: opening a franchise unit.

## Line items
| ID | Line item | Bucket | Unit | Description | Typical source |
|---|---|---|---|---|---|
| FR-01 | Initial franchise fee | one-time | currency | | franchisor's disclosure document |
| FR-02 | Build-out / leasehold improvements | one-time | currency | | franchisor's disclosure document; existing franchisees |
| FR-03 | Opening equipment and inventory | one-time | currency | | franchisor's disclosure document; existing franchisees |
| FR-04 | Working-capital reserve | one-time | currency | | franchisor's disclosure document; existing franchisees |
| FR-05 | Training / travel | one-time | currency | | franchisor's disclosure document |
| FR-06 | Rent / occupancy | fixed | currency per increment | | existing franchisees |
| FR-07 | Base labor | fixed | currency per increment | | existing franchisees |
| FR-08 | Technology / software fees | fixed | currency per increment | | franchisor's disclosure document |
| FR-09 | Insurance | fixed | currency per increment | | existing franchisees |
| FR-10 | Royalty | variable | % of revenue | | franchisor's disclosure document |
| FR-11 | Marketing / ad-fund contribution | variable | % of revenue | | franchisor's disclosure document |
| FR-12 | Cost of goods | variable | currency per unit | | existing franchisees |
| FR-13 | Revenue per unit per increment | revenue | currency per increment | With a ramp to maturity. | franchisor's disclosure document; existing franchisees |
| FR-14 | Franchise term | parameter | years | Checked against the horizon. | franchisor's disclosure document |
| FR-15 | Renewal / transfer fees | parameter | currency | Checked against the horizon. | franchisor's disclosure document |
(Bucket: one-time / fixed / variable / revenue / parameter)

## Notes
Figures typically come from the franchisor's disclosure document and existing franchisees. Ingesting the disclosure document as a Raw source turns them from `missing` into `sourced`. Check the franchise term and renewal or transfer fees against the horizon.
```

### Product Launch: `Projections/Presets/Preset - Product Launch.md`

```markdown
---
type: projection-preset
created: <today>
updated: <today>
tags: [type/projection-preset, status/active]
aliases: []
default-phases: [setup, ramp, steady state]
default-horizon: 12 months
---

# Preset - Product Launch

Use for: launching a product or service.

## Line items
| ID | Line item | Bucket | Unit | Description | Typical source |
|---|---|---|---|---|---|
| PL-01 | Development / build cost | one-time | currency | | |
| PL-02 | Launch marketing | one-time | currency | | |
| PL-03 | Tooling / setup | one-time | currency | | |
| PL-04 | Staff | fixed | currency per increment | | |
| PL-05 | Hosting / infrastructure | fixed | currency per increment | | |
| PL-06 | Tools | fixed | currency per increment | | |
| PL-07 | Cost of goods or service | variable | currency per unit | | |
| PL-08 | Customer acquisition cost | variable | currency per customer | | |
| PL-09 | Price per unit | revenue | currency per unit | | |
| PL-10 | Units or customers per increment | revenue | units per increment | With a launch ramp. | |
| PL-11 | Churn / repeat rate | revenue | % per increment | Where it applies. | |
(Bucket: one-time / fixed / variable / revenue / parameter)

## Notes
Where figures usually come from, and anything to check against the horizon.
```
