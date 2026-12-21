---
name: opportunity-cost-options-comparison
title: Opportunity Cost / Options Comparison
version: 4.3
kind: flavor
requires: [research, projections]
citation-rigor: standard
folders: [Options/, Outputs/Opportunity Cost Options Comparison/]
operations: [compare-options]
load-before:
  paths: [Options/, Outputs/Opportunity Cost Options Comparison/]
hooks:
  lint: module.md
  draft: module.md
  review: module.md
  plan-day: module.md
  build-projection: module.md
  update-projection: module.md
always: []
scaffold: [Options/_Template.md, Outputs/Opportunity Cost Options Comparison/_Template.md]
commands:
  - {"name": "compare-options", "args": "<option set>", "description": "Compare options with musts and wants, a weighted matrix, foreclosed costs and a regret check"}
---

# Opportunity Cost / Options Comparison

**Module version: 4.3**

**Use case:** comparing mutually exclusive options against what pursuing each one forecloses, via a musts/wants filter, weighted matrix, and foreclosed-cost analysis, gated by an explicit defer-or-decide check — distinct from Product Discovery / Decision-Making's single-opportunity scoring, this flavor is about the tradeoff between options rather than whether any one of them clears a bar on its own.

- **Folders:** `Options/` — one page per comparison decision (frontmatter: `type: options-comparison`, `status`, `musts`, `criteria`, `weights`, `defer-gate-result`, `target-date` [required when `defer-gate-result: defer` — when to revisit the decision]).
- **New pages:** options-comparison memo pages living in this flavor's own Outputs path.
- **Tags:** `#type/options-comparison`.
- **Comparison sequence convention:**
  1. **Defer gate** — before scoring anything, ask explicitly whether this decision must be made now, irrevocably, or can be deferred/partially committed/scaled into. If deferring is viable and cheaper than committing now, the recommendation is to defer and the rest of the sequence doesn't run.
  2. **Musts/wants filter** (Kepner-Tregoe) — any option failing a hard "must" is eliminated outright, before scoring begins.
  3. **Weighted matrix** (Pugh method) — surviving options scored against weighted criteria relative to a reference baseline.
  4. **Foreclosed-cost column** — for each non-chosen option, the explicit and implicit cost of not picking it, recorded alongside the matrix.
  5. **Regret check** — a **required** final step: record an explicit answer to "which option will I regret least" on the winning option, mirroring Kepner-Tregoe's own risk-analysis stage. The comparison is not complete without it.
- **Operations:**
  - `Operation: compare-options <option set>` — runs the full sequence above (defer gate → musts/wants filter → weighted matrix → foreclosed-cost column → regret check) and records it on an `Options/` page.
- **Projection profile (`options`):** after the musts/wants filter, `compare-options` offers — not forces, since not every comparison is financial — to run `Operation: build-projection` once per surviving option (`subject` = that option, linked from the `Options/` page). **Like-for-like enforced:** every option's projection in one comparison uses identical `period-start`, `increment`, `horizon`, `scenarios`, and `preset` (e.g. every franchise option from the Franchise preset); a mismatch is refused and flagged, never silently normalized, and changing one option's period parameters later prompts the same change across the rest. Projection summary outputs (break-even increment, peak cash need, horizon-end cumulative net) become available as economic criteria in the weighted matrix, and the foreclosed-cost column is quantified with the non-chosen option's horizon-end cumulative net and break-even timing relative to the chosen one. Open `impact: high` projection issues whose answers could change the ranking are stated as a defer-gate input, and listed in the memo as caveats on the recommendation. Workbooks are written under `Outputs/Opportunity Cost Options Comparison/`.
- **Output template:** `Outputs/Opportunity Cost Options Comparison/_Template.md` (see `modules/opportunity-cost-options-comparison/templates.md`; `Options/_Template.md` gives the comparison page's sections): an options-comparison memo skeleton (decision framed, defer-gate result, options considered, musts/wants filter results, weighted matrix, foreclosed-cost analysis, regret-check answer, recommendation) that `Operation: draft` fills when targeting this flavor's Outputs path.
- **Deadline hook:** when the defer gate's result is "defer," the `Options/` page's `target-date` feeds into both core `Operation: review`'s deadline sweep and `Operation: plan-day`'s morning synthesis — same underlying mechanism every other flavor's Deadline hook uses.
- **Boundaries addition:** `Operation: compare-options` is not complete without a recorded regret-check answer — a comparison page missing one is treated as a lint failure, not just a style note; a comparison page with `defer-gate-result: defer` and no `target-date` set is treated as a lint failure the same way; never state a foreclosed-cost claim without naming which specific alternative it's relative to; an economic criterion or foreclosed-cost figure taken from a projection cites that projection's `revision`, so a later update visibly invalidates a stale score.
- **Independence:** deliverables live under their own `Outputs/Opportunity Cost Options Comparison/` path, kept separate from any other active flavor's outputs.
- **Recommended plugins:** Bases/Dataview (filter comparisons by status, criteria, defer-gate result, or upcoming `target-date`).
