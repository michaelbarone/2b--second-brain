---
name: professional-base-roles-examples
kind: module-reference
module: professional-base
load-before: setting up roles in _2b/config/professional-base.json for the first time
---

# Professional Base: example roles

Part of Professional Base: read `modules/professional-base/module.md` first.

Six generic roles to start from when roles are first set up. Offer them as a list; add only the ones the user picks, through `Operation: config professional-base`, and change their wording to fit. Every check is `private` until the user says otherwise. None is a default.

| ID | Name | Focus areas | Example checks |
|---|---|---|---|
| `support-tier-2` | Support engineer, tier 2 | Ticket triage and resolution, customer communication, escalations, knowledge-base articles | Tickets waiting on the engineer past a set number of working hours; escalations without a handoff note |
| `support-tier-3` | Support engineer, tier 3 | Deep technical investigation, defect reports to engineering, coaching tier 2, recurring-problem analysis | Investigations open past a set age without an update; defects reported without reproduction steps |
| `sprint-engineer` | Sprint engineer | Planned work items, estimates, code review, delivery against the sprint | Items in progress past a set number of working days; reviews waiting on them |
| `integration-engineer` | Integration engineer | Connecting systems and third-party services, interface contracts, partner coordination | Integration issues waiting on a partner without a follow-up date |
| `qa-engineer` | QA engineer | Test planning, automated and manual testing, defect quality, release readiness | Items waiting in testing past a set number of working hours; defects without steps or severity |
| `implementation-engineer` | Implementation engineer | Customer onboarding and configuration, project milestones, handoff to support | Implementation milestones past their date; handoffs without notes |

Each picked role becomes an entry in `roles` with `id`, `name`, `description` (from the focus areas), `focus-areas` and `checks` (each with an `id`, a `description`, a `threshold` the user sets and `sharing: private`). Add a `reference` when the company has a role or ladder document registered as a source.
