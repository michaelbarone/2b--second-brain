---
name: audit-prd
kind: module-op
module: product-requirements
load-before: Operation: audit-prd
commands:
  - {"name": "audit-prd", "args": "<prd>", "description": "Audit a PRD read-only and report findings with proposed fixes"}
---

# Operation: audit-prd

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **`Operation: audit-prd <prd>`**: read-only. It reports findings and changes nothing but `last-audited`. Each finding has a stable ID (`A-001`), a severity ranked by impact, the evidence, a proposed fix, whether the fix would be MINOR or MAJOR, and the affected epics and tasks. Fixes go through `update-prd`, approved one at a time. Findings the user dismisses as intentional are recorded on the PRD and not raised again. It runs four passes:
  1. **New evidence since `last-audited`:** sources, Summaries and Concepts linked to the subject or cited by a requirement; new or superseded decisions; spike verdicts; projection revisions (citations older than the projection's last material revision); Opportunity score changes; resolved contradictions; answered questions. Each is traced to the requirements it bears on and on to their epics. Sources touching a listed rabbit hole are checked first, and evidence arguing against a no-go is flagged as reopening a scoping decision.
  2. **Consistency:** coverage gaps both ways; requirements with no acceptance criteria or no EARS fit; unsourced requirements with no open question; inline markers and question index disagreeing; duplicate or conflicting requirements; hub principle violations; epics or tasks building a no-go; MoSCoW balance.
  3. **Pins:** epics still pinned to an older MAJOR, and `needs-review` epics left unresolved.
  4. **Built vs. specified:** task agent records compared with the requirements their tasks cover, `built` tasks whose `built-against` MAJOR is older than current, and `built` tasks still waiting for `review-task`.
