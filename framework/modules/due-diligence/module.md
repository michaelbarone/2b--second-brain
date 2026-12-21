---
name: due-diligence
title: Due Diligence
version: 4.4
kind: flavor
requires: [research, projections]
citation-rigor: standard
folders: [Diligence/, Outputs/Due Diligence/]
operations: [raise-issue, resolve-issue, build-model]
load-before:
  paths: [Diligence/, Outputs/Due Diligence/]
hooks:
  ingest: module.md
  lint: module.md
  draft: module.md
  dashboard: module.md
  build-projection: module.md
  update-projection: module.md
always:
  - "A `severity: critical` diligence item is never marked resolved without a cited answer."
scaffold: [Diligence/_Template.md, Raw/_Financial Document Template.md, Outputs/Due Diligence/_Template.md]
commands:
  - {"name": "raise-issue", "args": "<question> <category> [opportunity]", "description": "Open a diligence issue with its category, severity and owner"}
  - {"name": "resolve-issue", "args": "<item> <answer>", "description": "Record a cited answer to a diligence issue and update its status"}
  - {"name": "build-model", "args": "<opportunity>", "description": "Build or update the due-diligence projection for an opportunity"}
---

# Due Diligence

**Module version: 4.4**

**Use case:** ingesting due-diligence source material (financial documents, business plans, meeting transcripts, and other data-room content) as citable Raw sources, extracting and cross-referencing the claims within them, tracking open questions/red flags through to resolution, and projecting the opportunity's financials on the Projections base — verifying whether an opportunity's underlying facts are trustworthy, distinct from whether it's worth pursuing (Product Discovery / Decision-Making), buildable (Product Feasibility), or the best of the available options (Opportunity Cost / Options Comparison). Composes with the standalone Meeting Transcript Ingestion module for the meeting-transcript half of its inputs, if that module is also active — no duplicate ingestion path.

- **Folders:** `Diligence/` — one page per open item/question (frontmatter: `type: diligence-item`, `category` [financial / legal / operational / hr / technology / commercial / environmental / regulatory], `status` [open / answered / blocking / resolved], `severity` [informational / watch / elevated / critical], `owner`, `opportunity` [optional wikilink to the Project/Opportunity page this diligence effort serves — same convention as Product Feasibility's `initiative` field], `source-docs` [wikilinks to the Raw source(s) that raised or answer the item]).
- **Financial-document ingest convention:** Raw frontmatter for financial/business-plan source types gains `document-type` (financial-statement / business-plan / cap-table / pro-forma / other) and `period` (the reporting period the document covers), so figures stay comparable across documents and time — distinguished by frontmatter, not a separate folder, same convention `Raw/` already uses for `source-type`.
- **Spreadsheet ingest convention:** a CSV/XLSX source gets the same `Raw/` treatment as any other source (key figures extracted into frontmatter/prose per the convention above) plus the original file is kept in `Assets/`, extending the vault's existing convention for non-markdown evidence rather than inventing a new storage location. The Raw page links to its `Assets/` original so the full tabular data can be reopened later.
- **Financial model (cost estimates, break-even analysis):** one `Projections/` page (plus its `.xlsx` workbook) per `opportunity`, built on the Projections base's shared skeleton — period grid (monthly over 12 months by default), cost buckets, revenue drivers, scenarios, break-even point and increment, peak cash need, confidence labels, open-issues table. This module contributes only the profile below.
- **Projection profile (`due-diligence`):** `build-projection` gathers assumptions from every `Diligence/` item and financial-document/spreadsheet `Raw` source linked to `opportunity` (`document-type`/`period` let figures line up to the right increment). A seller-supplied `document-type: pro-forma` is loaded as a comparison line beside the model, not as its assumptions — a disagreement with a sourced figure from another document raises a `conflict` issue routed through core Contradiction handling. **Issue routing:** any projection issue rated `impact: high` is promoted to a `Diligence/` item via `raise-issue` (`category: financial`, linked both ways), inheriting severity tracking and, if `elevated`/`critical`, the auto-created Board card; resolving that item via `resolve-issue` marks the linked projection issue `answered`/`resolved` in the same pass and prompts an `update-projection` run. Workbook written under `Outputs/Due Diligence/`.
- **Migration note (from 3.x to 4.0):** a vault that used the older `build-model` has `.xlsx` models under `Outputs/Due Diligence/` but no `Projections/` page. On the first `build-model` run for such an opportunity, ask the user whether to use the existing workbook as input; if yes, read its populated assumption cells into the new projection, keeping each cell's source note as that assumption's citation, and leave the old workbook in place. Anything unclear — ask the user rather than guessing; no attempt to auto-convert every workbook layout.
- **Cross-referencing convention:** no bespoke reconciliation mechanic — when a newly-ingested document's claim conflicts with one already recorded from an earlier document in the same diligence effort, it runs core contradiction handling (`core/ops/contradiction-handling.md`) as-is.
- **New pages:** diligence-memo pages living in this flavor's own Outputs path.
- **Tags:** `#type/diligence-item`, `#type/diligence-memo`.
- **Operations:**
  - `Operation: raise-issue <question> <category> [opportunity]` — creates a `Diligence/` page: records the question, `category`, an initial `severity` assessment, `owner`, `opportunity` link if given, `status: open`. If `opportunity` names a page with prior diligence items already linked to it, surfaces those items' status/severity as context first.
  - `Operation: resolve-issue <item> <answer>` — records the answer with a citation to the source document/claim that answers it, and moves `status` to `answered` (a documented answer now exists) or `resolved` (the underlying concern is fully closed) — the caller states which; never silently guessed.
  - `Operation: build-model <opportunity>` — shorthand kept for continuity: runs `Operation: build-projection <opportunity> due-diligence` on first use, and `Operation: update-projection` against that opportunity's existing `Projections/` page thereafter. All model behavior is the Projections base's, not redefined here.
- **Cross-module hand-off, not ownership:** a `Diligence/` item with `severity: elevated`/`critical`, or `status: blocking`, automatically gets a `Projects/Board.md` card — a deliberate departure from Meeting Transcript Ingestion's confirm-then-place default, since reaching high severity via `raise-issue`/`resolve-issue` is already a deliberate, sourced act, not unreviewed candidate text. The card states which `Diligence/` item raised it and why, and carries the matching `#status/blocked`/`#status/waiting-on-answer` tag from core Projects (`core/ops/projects.md`) for highlighting. This module never owns the card afterward, only raises it.
- **Output template:** `Outputs/Due Diligence/_Template.md` (memo / risk register: open items by category and severity, resolved items with their citations, outstanding blockers, overall read; see `modules/due-diligence/templates.md`), which `Operation: draft` fills when targeting this flavor's Outputs path. `Diligence/_Template.md` and `Raw/_Financial Document Template.md` come from the same file.
- **Boundaries addition:** a `severity: critical` item is never marked `resolved` without a cited answer — a lint failure, not a style note; `document-type`/`period` are required Raw frontmatter on any source ingested specifically for a diligence effort (an `opportunity` link present), optional otherwise; an auto-created Board card is kept in sync with its originating item's status/severity in the same pass as any change that affects it; the Projections base's no-fabricated-number and every-unsourced-assumption-has-an-issue boundaries apply in full; a promoted projection issue and its `Diligence/` item never diverge in status — whichever is updated, the other follows in the same pass.
- **Dashboard contribution:** a counts widget — open items by severity, most severe unresolved item surfaced by name. A Bases/Dataview query, no new plugin needed.
- **Independence:** deliverables (memos and `.xlsx` financial models alike) live under their own `Outputs/Due Diligence/` path, kept separate from any other active flavor's outputs.
- **Tooling note:** the workbook's spreadsheet-authoring dependency belongs to the Projections base — without it, the `Projections/` page's markdown period grid is the full model. Every `Diligence/` mechanic works with no such capability.
- **Recommended plugins:** Bases/Dataview (filter `Diligence/` items by category, status, severity, or `opportunity`).
