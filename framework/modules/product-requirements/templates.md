---
name: product-requirements-templates
kind: module-reference
module: product-requirements
load-before: creating any Product Requirements page, or scaffolding the module
---

# Product Requirements: page templates

Part of Product Requirements: read `modules/product-requirements/module.md` first.

## Scaffolded pages

Written when the module is enabled, with empty dates:

- `PRDs/_Template.md` (PRD page)
- `PRDs/_Hub Template.md` (project hub)
- `PRDs/_Epic Template.md`
- `PRDs/_Task Template.md`

Hubs, PRDs, epics and tasks are written into each project's folder (`PRDs/<Project>/`) by the operations, following the sections in `module.md`. Tables stay plain markdown.

## Page templates

### Project hub: `PRDs/_Hub Template.md`

Written as `PRDs/<Project>/PRD Hub - <Project>.md` by `create-prd` when a project is new.

```markdown
---
type: prd-hub
created:
updated:
tags: [type/prd-hub, status/active]
aliases: []
key:                 # short project key, unique in the vault (e.g. ALP)
subject:             # [[Opportunity, Project or Entity page]] the project is about
project:             # [[core project page]], filled once plan-project runs
repo:                # local path or repository URL for the project's code or working files; defaults to `prd-repo` from ## Vault config
---

# PRD Hub - <Project>

## Principles and constraints
(optional) Standing rules every PRD and audit in the project checks, such as platform, security or stack constraints, each cited or marked as a decision.

## PRDs
(Bases/Dataview view of this project's PRDs)

## Epics
(Bases/Dataview view of this project's epics)

## Related prior work
Links to epics, decisions and spikes from other projects, for context only.
```

### PRD: `PRDs/_Template.md`

Written as `PRDs/<Project>/PRD - <Name>.md`.

```markdown
---
type: prd
created:
updated:
tags: [type/prd, status/active]
aliases: []
key:
hub:
subject:
version: 0.1
status: draft        # draft / baselined / building / shipped / superseded
baselined:
appetite:
task-detail: agent   # agent / checklist
problem-style: pitch # pitch / pr-faq
last-audited:
open-questions: 0
uncovered-musts: 0
---

# PRD - <Name>

**Status:** v0.1 · <n> of <m> requirements sourced · <k> open questions · <j> uncovered Musts

## Problem
## Goals and success metrics
| ID | Metric | Target | Source |
|---|---|---|---|
## Users and journeys
## Appetite
## Requirements
| ID | Requirement | Type | Priority | Acceptance criteria | Source | Confidence | Status | Since |
|---|---|---|---|---|---|---|---|---|
## Not doing
## Rabbit holes
## Constraints
## Economics
## Decisions
## Open questions
| ID | Question | Kind | Affects | Impact | Next step | Status | Answer | Date answered |
|---|---|---|---|---|---|---|---|---|
## Epics and coverage
## Dismissed audit findings
## Version log
```

### Epic: `PRDs/_Epic Template.md`

Written as `PRDs/<Project>/Epics/Epic - <Epic ID> <Name>.md`.

```markdown
---
type: epic
created:
updated:
tags: [type/epic, status/active]
aliases: []
id:
hub:
prds: []
prd-pins: []
prd-history: []
covers: []
after: []
status: planned      # planned / in-progress / built / done / needs-review / retired
hill: unknown        # unknown / figuring-out / figured-out / building / done
hill-updated:
related-prior: []
---

# Epic - <ID> <Name>

## Goal
## Covers
## Approach
## Rabbit holes and no-gos
## Prior related work
## Tasks
## Hill log
## Change log
```

### Task: `PRDs/_Task Template.md`

Written as `PRDs/<Project>/Epics/<Epic ID>/Task - <Task ID> <Name>.md` when a PRD uses `task-detail: agent`.

```markdown
---
type: prd-task
created:
updated:
tags: [type/prd-task, status/active]
aliases: []
id:
epic:
covers: []
after: []
status: todo         # todo / in-progress / built / done / blocked
built-against:
optional: false
---

# Task - <ID> <Name>

## Goal
## Acceptance checks
## Files and current state
## Must preserve
## Notes from the previous task
## References
- Before <action>, read [[<page>#<heading>]]
## Agent instructions
Work in <repo from the PRD hub>. Do the goal and meet every acceptance check; touch only what this task needs and keep what it must preserve. When finished, fill in the Agent record below (changes, files, tests run and their results, each acceptance check with its evidence, deviations, new questions), set `status: built` and `built-against`, and stop. Never set `status: done`: the vault agent reviews this task against its acceptance checks and the PRD, and the user approves it before it is marked done. If a check can't be met, or the task looks wrong, say so in the Agent record and stop.
## Agent record
(written by the coding agent: changes, files, tests run and results, evidence for each acceptance check, deviations, new questions)
## Review
(written by the vault agent's review-task: each acceptance check, confirmed or not, with its evidence, and the user's decision)
```
