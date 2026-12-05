---
name: product-requirements-templates
kind: module-reference
module: product-requirements
load-before: creating any Product Requirements page, or scaffolding the module
---

# Product Requirements: page templates

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **Page templates:** scaffolded with this module as `PRDs/_Template.md` (PRD page), `PRDs/_Hub Template.md`, `PRDs/_Epic Template.md` and `PRDs/_Task Template.md`, following the sections above. Tables stay plain markdown.
  - **PRD page:**
    ```
    ---
    type: prd
    key:
    hub:
    subject:
    version: 0.1
    status: draft
    baselined:
    appetite:
    task-detail: agent
    problem-style: pitch
    last-audited:
    open-questions: 0
    uncovered-musts: 0
    aliases: []
    tags: [type/prd, status/draft]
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
  - **Epic page:**
    ```
    ---
    type: epic
    id:
    hub:
    prds: []
    prd-pins: []
    prd-history: []
    covers: []
    after: []
    status: planned
    hill: unknown
    hill-updated:
    related-prior: []
    aliases: []
    tags: [type/epic, status/planned]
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
  - **Task page:**
    ```
    ---
    type: prd-task
    id:
    epic:
    covers: []
    after: []
    status: todo
    built-against:
    optional: false
    aliases: []
    tags: [type/prd-task, status/todo]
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
