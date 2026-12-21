---
name: audit-projection
kind: module-op
module: projections
load-before: Operation: audit-projection
commands:
  - {"name": "audit-projection", "args": "<projection>", "description": "Audit a projection read-only and report findings with proposed fixes"}
---

# Operation: audit-projection

Part of Projections: read `modules/projections/module.md` first.

- `Operation: audit-projection <projection>` — read-only: reports findings and changes nothing except `last-audited`. Each finding gets a stable ID (`A-001`), a severity ranked by its effect on the summary outputs, the evidence, a proposed fix, and whether the fix would be a material revision. Fixes go through `update-projection` (the finding is its trigger), approved one at a time; findings the user dismisses as intentional are listed on the page and not raised again. Four passes: (1) **new evidence since `last-audited`** — Raw sources, Summaries, decisions and meeting notes linked to `subject` or to a page an assumption cites, newly resolved contradictions, and answers given elsewhere in the vault, each traced to the assumptions it bears on (via their sources and `affects`) and on to the output lines; (2) **consistency** — a non-`sourced` assumption with no open issue, a `sourced` assumption contradicted by a newer source, one figure stated with different values here and on another vault page (a decision memo, a PRD, a diligence item), an `estimated` value with a vague basis, and stale sources (Currency check); (3) **downstream citations** — pages citing a revision older than `last-material-revision`; (4) **decision readiness** — for `purpose: decision`, what still stands between the projection and decision-ready. `Operation: review` offers `audit-projection` for any projection whose subject has new linked material since `last-audited`.
