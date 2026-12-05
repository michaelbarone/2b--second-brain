---
name: projections-templates
kind: module-reference
module: projections
load-before: creating any Projections page, or scaffolding the module
---

# Projections: page templates

Part of Projections: read `modules/projections/module.md` first.

- **Page templates:** scaffolded with this module as `Projections/_Template.md` (projection page) and `Projections/Presets/_Template.md` (preset page); the two starter presets are written in the preset format from the line items listed under Presets above. `build-projection` fills the projection template; tables stay plain markdown so they render without any plugin.
  - **Projection page:**
    ```
    ---
    type: projection
    subject:
    profile: generic
    preset:
    period-start:
    increment: month
    horizon: 12 months
    scenarios: [low, base, high]
    revision: 1
    last-material-revision: 1
    purpose: exploratory
    decision-ready:
    status: draft
    open-issues: 0
    high-impact-issues: 0
    last-updated:
    last-audited:
    workbook:
    board-card:
    aliases: []
    tags: [type/projection, status/draft]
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
  - **Preset page:**
    ```
    ---
    type: projection-preset
    default-phases: [setup, ramp, steady state]
    default-horizon: 12 months
    aliases: []
    tags: [type/projection-preset]
    ---

    # Preset — <Name>

    Use for: <kind of business or deal>

    ## Line items
    | ID | Line item | Bucket | Unit | Description | Typical source |
    |---|---|---|---|---|---|
    (Bucket: one-time / fixed / variable / revenue / parameter)

    ## Notes
    Where figures usually come from, and anything to check against the horizon.
    ```
