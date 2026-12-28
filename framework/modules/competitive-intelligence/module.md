---
name: competitive-intelligence
title: Competitive Intelligence
version: 4.3
kind: flavor
requires: [research]
citation-rigor: standard
folders: [Outputs/Competitive Intelligence/]
operations: [research-competitor]
load-before:
  paths: [Outputs/Competitive Intelligence/]
hooks:
  ingest: module.md
  draft: module.md
always: []
scaffold: [Outputs/Competitive Intelligence/_Template.md]
commands:
  - {"name": "research-competitor", "args": "<entity> <objective>", "description": "Research a competitor against a stated objective, flagging claims that need primary verification"}
---

# Competitive Intelligence

**Module version: 4.3**

**Use case:** tracking how entities (competitors, products, markets) change over time. Narrowed from the former "Product / Competitive Intelligence" module back to its original scope — discovery, ideation, and prioritization work now belongs to the separate Product Discovery / Decision-Making flavor below instead.

- **Frontmatter additions on Entities:** `last-updated-by-source` (which summary most recently touched this entity's facts) so the entity page reads as a living, versioned record rather than a static one; `company: [[CompanyName]]` (and similar) as a wikilink value per the core property-links convention, so the company page becomes an auto-aggregating hub of every product/comparison that names it.
- **Entity convention:** uses the core append-don't-overwrite Entity-timeline convention (the kernel's Conventions) for how facts update over time, and core contradiction handling (`core/ops/contradiction-handling.md`) for what happens when an update actually conflicts rather than extends. This flavor's own addition is the `last-updated-by-source`/`company:` frontmatter above, which turns that timeline into a queryable, auto-aggregating record rather than just a chronological note.
- **New pages:** feature-comparison matrix pages (one per comparison the user wants to track, e.g. "Product A vs Product B") living in this flavor's own Outputs path.
- **Tags:** `#type/comparison`.
- **Concepts convention:** a market-move timeline tracks significant competitor moves chronologically, each entry citing its source summary. Each entry (and each comparison-matrix row) carries a **Fact / Impact / Response** structure — Fact (what happened), Impact (what it means for the vault's own position), Response (what to do about it, if anything).
- **Operations:**
  - `Operation: research-competitor <entity> <objective>` — states the objective first, sweeps public/secondary sources broadly (finding who the competitors are is an enumerate at `exhaustive`, and confirming a competitor's own site or account a resolve at `confirm`, per `core/ops/search.md`), then flags which claims need primary/human verification rather than treating everything as equally in need of expensive verification. Runs on demand, not a fixed schedule — a set of named trigger signals (contract expirations, new technology installs, product removals, hiring shifts, funding events, review-trend shifts, a competitor mention surfacing elsewhere) are cues worth running it early rather than waiting for the next scheduled pass.
- **Output template:** `Outputs/Competitive Intelligence/_Template.md` (comparison matrix and market-move timeline; see `modules/competitive-intelligence/templates.md`), which `Operation: draft` fills when targeting this flavor's Outputs path. The same file lists the fields this module adds to `Wiki/Entities/_Template.md`.
- **Boundaries addition:** never state a competitive claim without a citation (this flavor's own reading of its `standard` citation-rigor declaration — no mandatory pinpoint in-link, but a citation is never optional); explicitly mark speculation about competitor intent as `unverified`.
- **Independence:** deliverables live under their own `Outputs/Competitive Intelligence/` path, kept separate from any other active flavor's outputs.
- **Recommended plugins:** Bases/Dataview (build the feature-comparison matrices and filter Entities by `last-updated-by-source` or `company`), a web clipper (importing competitor pages/announcements into `Raw/`).
