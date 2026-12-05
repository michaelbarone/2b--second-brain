---
name: academic-paper
title: Academic Paper
version: 2.1
kind: flavor
requires: [research]
citation-rigor: strict
folders: [Outputs/Academic Paper/]
operations: []
load-before:
  paths: [Outputs/Academic Paper/]
hooks:
  ingest: module.md
  lint: module.md
  draft: module.md
always: []
scaffold: [Outputs/Academic Paper/_Template.md]
---

# Academic Paper

**Module version: 2.1**

**Use case:** an output that has to survive a citation audit — a paper, thesis, or grounded research deliverable. Extracted from the former "Research / Academic" module and narrowed to just this flavor's own discipline, now that shared sourcing mechanics live in the Research base module (`modules/research/module.md`).

- **Claim discipline — the defining rigor of this flavor:** Concepts pages are held to an atomic-sentence standard — one claim per sentence, and every sentence carries **two links**: one to the Source Note (network connectivity) and one pinpoint "in-link" straight to the exact highlight/location in the original material (PDF++ page/selection link, a block reference, or equivalent) so the claim can be double-checked in one click. This is the module's strict reading of the core "deep citation" convention, and the concrete behavior behind its `strict` citation-rigor declaration.
- **Summary format addition:** literature-review style — summaries note methodology and limitations, not just findings.
- **Output template:** `Outputs/Academic Paper/_Template.md`, the paper/thesis-shaped skeleton (abstract, sections, references) in `modules/academic-paper/templates.md`, which `Operation: draft` fills when targeting this flavor's Outputs path.
- **Boundaries addition:** an Outputs claim with no citation is treated as a lint failure, not just a style note; a Concepts claim with only one link (Source Note but no pinpoint in-link, or vice versa) is flagged the same way.
- **Independence:** deliverables live under their own `Outputs/Academic Paper/` path (naming may be adjusted per vault, same as the core `Outputs/` rename option), kept separate from any other active flavor's outputs.
