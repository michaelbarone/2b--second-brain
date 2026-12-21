---
name: product-discovery-decision-making
title: Product Discovery / Decision-Making
version: 3.2
kind: flavor
requires: [research, projections]
citation-rigor: standard
folders: [Opportunities/, Outputs/Product Discovery/]
operations: [score-idea]
load-before:
  paths: [Opportunities/, Outputs/Product Discovery/]
hooks:
  lint: module.md
  draft: module.md
  dashboard: module.md
  build-projection: module.md
  update-projection: module.md
always: []
scaffold: [Opportunities/_Template.md, Outputs/Product Discovery/_Template.md]
commands:
  - {"name": "score-idea", "args": "<opportunity or solution>", "description": "Score an opportunity or solution with RICE, or ICE when reach data is missing"}
---

# Product Discovery / Decision-Making

**Module version: 3.2**

**Use case:** deciding what to build or pursue — opportunity mapping, needs identification, and evidence-informed prioritization. Split out from the former "Product / Competitive Intelligence" module's accumulated discovery/ideation material, which was solving a different problem than tracking competitor timelines (that stays with the Competitive Intelligence flavor above).

- **Folders:** `Opportunities/` — one page per outcome being pursued, structured as an Opportunity Solution Tree (outcome → opportunity → solution → assumption-test), with a `market-size` field (a rough SOM — Serviceable Obtainable Market — estimate, not TAM) populated during mapping, before scoring.
- **New pages:** decision-memo pages living in this flavor's own Outputs path.
- **Tags:** `#type/opportunity`, `#type/decision-memo`.
- **Discovery convention:** operates continuously, as a parallel always-on track rather than a one-time exercise — opportunities get added and reprioritized as evidence accumulates, not just when a decision deadline hits.
- **Needs-identification convention:** populate opportunities with real switching evidence (why a customer chose, switched to, or switched away from something) rather than assumptions.
- **Operations:**
  - `Operation: score-idea <opportunity or solution>` — score using RICE (reach × impact × confidence ÷ effort) when reach data exists, or ICE (impact × confidence ÷ effort) as a simpler fallback when it doesn't. Records the score and its inputs on the relevant page, cites the evidence behind each input, and surfaces the opportunity's `market-size` (SOM) estimate alongside the score as qualifying context — not multiplied into the RICE/ICE formula itself.
- **Projection profile (`launch`):** `Operation: build-projection <opportunity or solution> launch` projects a product launch, `subject` being the `Opportunities/` page. Default phases become `setup → launch → ramp → steady state`. **SOM cap:** projected unit volume in any increment is checked against the opportunity's `market-size` (SOM); exceeding it raises a `weak` issue rather than being silently clipped, and a missing `market-size` raises a `missing` issue. `score-idea`'s Effort input may cite the projection's setup-phase cost and duration (with its `revision`). Once a decision memo recommends pursuing, the projection's phases are offered as seed milestones to core `Operation: plan-project` — offered, never auto-created. Workbooks are written under `Outputs/Product Discovery/`.
- **Output template:** `Outputs/Product Discovery/_Template.md`, the decision-memo skeleton (opportunity, evidence, options considered, recommendation, score) in `modules/product-discovery-decision-making/templates.md`, which `Operation: draft` fills when targeting this flavor's Outputs path.
- **Boundaries addition:** never state a prioritization score without recording the evidence behind its inputs; a scored opportunity with no supporting evidence is treated as a lint failure, not just a style note.
- **Independence:** deliverables live under their own `Outputs/Product Discovery/` path, kept separate from any other active flavor's outputs.
- **Dashboard contribution:** a counts widget — opportunities currently under assessment (`Opportunities/` page count, ideally split by stage: unscored / scored / decided), plus most recent `score-idea` results. A Bases/Dataview query, no new plugin needed.
- **Recommended plugins:** Bases/Dataview (filter/sort opportunities and decision memos by score, status, or evidence count).
