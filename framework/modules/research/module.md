---
name: research
title: Research
version: 2.3
kind: base
requires: []
folders: []
operations: [track-citation]
load-before:
  paths: [Bibliography.md]
hooks:
  ingest: module.md
  lint: module.md
  draft: module.md
  dashboard: module.md
always: []
setup:
  - {"key": "research-sources", "ask": "Keep source credibility on each Raw source page, or on separate pages in Sources/ for finer-grained tracking?", "options": ["raw", "sources-folder"], "default": "raw", "folders": {"sources-folder": ["Sources/"]}, "scaffold": {"sources-folder": ["Sources/_Template.md"]}}
scaffold: [Bibliography.md]
commands:
  - {"name": "track-citation", "args": "<claim> <source>", "description": "Record which source backs which claim, for citation audits"}
---

# Research

**Module version: 2.3**

**Base module — never selected on its own; pulled in automatically by any flavor that requires it (Academic Paper, Competitive Intelligence, Product Discovery / Decision-Making, Product Feasibility, Opportunity Cost / Options Comparison, Due Diligence, Investment Strategy, Product Requirements).**

**Use case:** the shared sourcing/citation substrate for any flavor that needs to track where its claims come from — gather sources, rate/tag them, keep them citable. Owns no fixed citation-rigor level or output shape of its own; that's each flavor's own contribution (see `core/ops/config.md`).

- **Folders:** `Sources/` only with `research-sources: sources-folder` in `## Vault config` (finer-grained credibility tracking than `Raw/`); with the default, `raw`, credibility lives directly on `Raw/` source pages via frontmatter. `Bibliography.md` exists either way.
- **Frontmatter additions:** `credibility` (primary / secondary / tertiary, peer-reviewed y/n), `rating`, `intent` (why this source was pulled in — e.g. "background" vs. "for manuscript X"), `year`, `cited-by` (back-reference list, usually auto-derivable from links but explicit for citation-heavy vaults). Optional: `self-interested: true` (see Self-interested sources) and `recheck-after` (a number of days; see Volatile facts).
- **Self-interested sources:** a source speaking for itself or its maker (a vendor's marketing page, a press release, a store or Marketplace listing, a company's own business plan or pitch) is evidence of what that party says and, when it's a product's own documentation, of what the product is documented to do. On its own it never supports a claim that buyers want something, that a product is widely adopted, or that it performs or scales as claimed. Those need an independent source: customer reviews, analyst or practitioner reports, public pricing or usage data, or a spike or test. Until one exists, write the claim as attributed ("<Vendor> says …"). This is a separate judgment from the source's `credibility` tier: say so in its Summary, and set `self-interested: true` on the source page if the vault wants `lint` to check it.
- **Volatile facts:** some sources hold facts that change without notice, such as prices, plans and limits, API rate limits, webhook or event support, permission models, store and Marketplace rules, and product features and availability. Give such a source `recheck-after: <days>` when it's ingested, if the facts it backs will be reused. A claim citing it points at its `Raw/` capture, and that capture's date is the date the fact was checked. Before a fact from a source past its `recheck-after` is used in an Outputs page, a feasibility verdict, a score's inputs or a PRD requirement's basis, capture the page again as a new `Raw/` page (Raw is never edited) and run ingest's usual comparison; a changed fact goes through the Entity timeline and core contradiction handling (`core/ops/contradiction-handling.md`). There is no default window: a source without `recheck-after` isn't checked. Travel Planning, Physical Projects and core Projects keep their own rules for their kinds of fact.
- **Tags:** `#type/citation` if `Sources/` is split out as its own kind.
- **New pages:** `Bibliography.md` (scaffolded from `modules/research/templates.md`, as is `Sources/_Template.md` with `research-sources: sources-folder`; with `raw`, the source fields are added to `Raw/_Template.md`) — running reference list, shared across every active flavor (not duplicated per flavor), auto-updated whenever a source is ingested.
- **Operations:**
  - `Operation: track-citation <claim> <source>` — record which source backs which specific claim, for later audit of citation density on any Outputs page.
- **lint addition:** list Outputs pages, feasibility verdicts, scores and PRD requirements that cite a source past its `recheck-after`, and Outputs claims whose only citations are `self-interested: true` sources, for the user to re-check or reword as attributed. Reports only; changes nothing.
- **Migration note (from 1.x to 2.0):** existing sources have neither new field. Offer a list of likely candidates (documentation, pricing, listing and vendor pages) for the user to mark with `recheck-after` or `self-interested: true`; set only what they choose. Nothing else changes.
- **Dashboard contribution:** a simple counts widget — total ingested sources (`Raw/` + `Sources/` if split out), broken down by `credibility` tier if that frontmatter is populated consistently; `Bibliography.md` entry count. A Bases/Dataview count query, not anything requiring a new plugin.
- **Recommended plugins:** PDF++ (deep-link into PDF highlights/selections), a web clipper (importing external articles into `Raw/`), Bases/Dataview (reading lists sorted by `rating`/`intent`/`year`).
