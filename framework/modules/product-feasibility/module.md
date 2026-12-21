---
name: product-feasibility
title: Product Feasibility
version: 3.2
kind: flavor
requires: [research]
citation-rigor: standard
folders: [Feasibility/, Outputs/Product Feasibility/]
operations: [run-spike]
load-before:
  paths: [Feasibility/, Outputs/Product Feasibility/]
hooks:
  lint: module.md
  draft: module.md
  dashboard: module.md
always: []
scaffold: [Feasibility/_Template.md, Outputs/Product Feasibility/_Template.md]
commands:
  - {"name": "run-spike", "args": "<question> [initiative]", "description": "Run a time-boxed feasibility spike on one narrow question"}
---

# Product Feasibility

**Module version: 3.2**

**Use case:** assessing whether a proposed product or initiative is actually buildable — narrowed to Technical and Operational feasibility (Scheduling as a secondary check), assessed via time-boxed, initiative-linked spikes, as distinct from whether it's worth building (Product Discovery / Decision-Making) or how it compares to the alternatives (Opportunity Cost / Options Comparison).

- **Folders:** `Feasibility/` — one page per spike/investigation (frontmatter: `type: feasibility-spike`, `initiative` [optional wikilink to the Project/Opportunity page this spike serves], `question`, `dimension` [technical / operational / scheduling], `status`, `time-boxed-hours`, `verdict`).
- **New pages:** feasibility-memo pages living in this flavor's own Outputs path.
- **Tags:** `#type/feasibility-spike`, `#type/feasibility-memo`.
- **Dimension convention:** a narrowed TELOS — **Technical** (available technology, team skills, integration — including PIECES's Control and Information categories as sub-checks: security/oversight requirements, data quality/availability) and **Operational** (can existing organizational systems/processes support it — including PIECES's Efficiency and Service categories as sub-checks: workflow fit, stakeholder impact) as the assessed core, **Scheduling** as a secondary check. Economic and Legal feasibility stay explicitly out of scope (Economic belongs to Opportunity Cost / Options Comparison's territory; Legal isn't covered by any current flavor). PIECES folds in as sub-checks within TELOS's existing dimensions rather than as its own parallel framework.
- **Operations:**
  - `Operation: run-spike <question> [initiative]` — a time-boxed investigation scoped to one narrow, answerable question against one dimension. The question should specify whether it's PoC-level ("can this be built at all") or Prototype-level ("how would it work"). If `initiative` names a page with prior spikes already linked to it, surfaces those spikes' questions and verdicts as context before starting the new investigation, rather than starting blind. Creates a `Feasibility/` page recording the question, dimension, initiative link (if any), time box, and outcome: a verdict (feasible / not feasible / feasible with caveats) or an explicit "invest more time" decision — never a silent non-answer.
- **Initiative linking convention:** spikes stay independent by default — running one doesn't create or update anything beyond its own page. Tagging multiple spikes for the same initiative with a shared `initiative` link is what makes them chainable: each new spike gets prior spikes' context per the behavior above, and `Operation: draft`, when targeting a feasibility memo for that initiative, gathers every `Feasibility/` page sharing that link into one memo — the same generic gather-and-flag-gaps mechanism `draft` already uses for every other flavor, now able to group by `initiative` as well as by topic tag.
- **Output template:** `Outputs/Product Feasibility/_Template.md`, the feasibility-memo skeleton (question, dimensions assessed, linked spike results per dimension, overall verdict, named risks) in `modules/product-feasibility/templates.md`, which `Operation: draft` fills when targeting this flavor's Outputs path.
- **Boundaries addition:** never declare a dimension feasible without at least one completed spike backing it — a verdict with no linked `Feasibility/` page is treated as a lint failure, not just a style note; a spike that hits its time box without a clear verdict must record "invest more time" explicitly.
- **Independence:** deliverables live under their own `Outputs/Product Feasibility/` path, kept separate from any other active flavor's outputs.
- **Dashboard contribution:** a counts widget — open vs. resolved spikes (`Feasibility/` page count by `status`), most recent verdicts. A Bases/Dataview query, no new plugin needed.
- **Recommended plugins:** Bases/Dataview (filter spikes by dimension, status, verdict, or `initiative`).
