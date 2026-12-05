---
name: product-requirements
title: Product Requirements
version: 2.2
kind: flavor
requires: [research]
citation-rigor: standard
folders: [PRDs/, Outputs/Product Requirements/]
operations: [create-prd, update-prd, plan-epics, review-task, audit-prd]
load-before:
  paths: [PRDs/, Outputs/Product Requirements/]
hooks:
  review: module.md
  dashboard: module.md
  archive: module.md
  draft: module.md
  plan-project: module.md
  check-project: module.md
  close-project: module.md
  new-board: module.md
always:
  - "Never mark a PRD task `done` on the coding agent's word alone; it stops at `built`, `review-task` presents the vault agent's findings, and the task becomes `done` only on the user's yes."
  - "Never reuse a requirement, journey, metric, decision or question ID."
setup:
  - {"key": "prd-repo", "ask": "Where does the code or working files for this vault's products usually live (a local path or repository URL)? New PRD hubs offer it as their repo; each hub can still name its own.", "default": "none"}
scaffold: [PRDs/_Template.md, PRDs/_Hub Template.md, PRDs/_Epic Template.md, PRDs/_Task Template.md]
---

# Product Requirements

**Module version: 2.2**

**Use case:** writing versioned product requirements documents (PRDs) from vault research, breaking each PRD version into epics and tasks within one project, and auditing a PRD against new research, decisions and what has actually been built. **Requires the Research base module** for sourcing and credibility mechanics.

- **Folders:** `PRDs/<Project>/`, one folder per project (a product or initiative, the context every PRD and epic in it shares). It holds:
  - `PRD Hub - <Project>.md`
  - `PRD - <Name>.md`, one per PRD (a project may have several, e.g. one per release or feature area)
  - `Versions/` (frozen snapshots)
  - `Epics/Epic - <Epic ID> <Name>.md`
  - `Epics/<Epic ID>/Task - <Task ID> <Name>.md` (task pages, when a PRD uses `task-detail: agent`)

  Page names carry their IDs, so the same epic name in two projects never collides.
- **Project hub (`PRD Hub - <Project>.md`):**
  - frontmatter: `type: prd-hub`, `key` (a short project key, e.g. `ALP`, unique in the vault), `subject` (the Opportunity, Project or Entity page the project is about), `project` (the core project page, filled once `plan-project` runs), `repo` (where the project's code or working files live, a local path or repository URL, named in every task's agent instructions; a new hub offers `prd-repo` from `## Vault config` when it's set);
  - sections: **Principles and constraints** (optional standing rules every PRD and audit in the project checks, such as platform, security or stack constraints, each cited or marked as a decision), **PRDs** and **Epics** (Bases/Dataview views), **Related prior work** (links to epics, decisions and spikes from other projects, for context only).
- **IDs:** stable and never reused, so a requirement can be matched across versions and traced through epics to tasks.
  - Each PRD has its own `key`, unique in the vault (e.g. `CHK`).
  - IDs within a PRD: requirements `CHK-R012`, journeys `CHK-J02`, success metrics `CHK-M01`, decisions `CHK-D005`, open questions `CHK-Q004`.
  - Epics take the project key (`ALP-E03`); tasks take their epic's (`ALP-E03-T02`).
  - A removed item keeps its row and its ID.
- **Versions (`MAJOR.MINOR`, the same convention as Use Cases files):** the rules borrow SemVer's idea of judging a bump against a declared interface, here the set of requirement IDs and what each one means. Three-part versions were considered and left for later.

  | Change | Bump | Effect on epics |
  |---|---|---|
  | A requirement removed, or its meaning changed; a Must dropped; the problem or appetite changed | MAJOR | snapshot frozen; epic pass runs |
  | A requirement added; a Should/Could re-prioritised; a requirement deprecated; wording clarified or edited | MINOR | none: epic pins stay valid |
  | A delivery change (how or when it's built, not what's required) | none | recorded on the epic or project instead |

  - `0.x` is a draft. `update-prd <prd> baseline` makes it `1.0`, the first version epics may pin to.
  - A requirement is deprecated in a MINOR, with a reason and its replacement, before it's removed in a MAJOR, so epics that cover it get a version's warning.
  - **Snapshot on MAJOR:** the outgoing version is copied whole to `Versions/PRD - <Name> v<MAJOR>.md` (its last MINOR included) and never edited again. The living page continues as the new MAJOR. MINOR changes are recorded at requirement level in the version log, so no MINOR snapshot is taken.
  - **Epics pin to a MAJOR version**, e.g. `PRD - Checkout@2`, and every `2.x` satisfies the pin. A MINOR change never requires re-linking an epic.
  - **The epic pass on a MAJOR bump:**
    - An epic pinned to the old MAJOR whose covered requirements are all unchanged is carried forward automatically: its pin moves to the new MAJOR, the old pin goes to `prd-history`, and both pages log it.
    - An epic covering a changed or removed requirement gets `status: needs-review`, with those IDs listed. The user chooses one of:
      - **re-pin**, when it still holds;
      - **revise**: tasks already built keep the old value, and a new task carries the change;
      - **split**: the part still pinned to another PRD in the project stays, and the changed part becomes a new epic;
      - **retire**.
  - Each task records the exact version it was built against (`built-against: PRD - Checkout@2.3`).
- **PRD page (`PRD - <Name>.md`):** states what and why, never how. Implementation choices go to epics, and the page aims to stay under about 3,000 words.
  - Frontmatter: `type: prd`, `key`, `hub`, `subject`, `version`, `status` (`draft` / `baselined` / `building` / `shipped` / `superseded`), `baselined` (date of 1.0), `appetite`, `task-detail` (`agent` / `checklist`), `problem-style` (`pitch` / `pr-faq`), `last-audited`, `open-questions`, `uncovered-musts`.
  - Sections:
    - **Status:** "n of m requirements sourced · k open questions · j uncovered Musts", always at the top, next to the version.
    - **Problem:**
      - `pitch` style (default): one concrete story of where things fail today, linked to the Opportunity's evidence.
      - `pr-faq` style: a short customer-facing announcement plus external and internal FAQs. The internal FAQ's economics questions link to the projection rather than answering them in prose.
    - **Goals and success metrics** (`M` IDs).
    - **Users and journeys** (`J` IDs), linked to Opportunity and switch-interview pages where they exist.
    - **Appetite:** a ceiling on time, effort or money, set before the solution; scope gives way to it. It differs from a core project budget, which is a forecast. A version that tries to do several unrelated things gets split into narrower PRDs, each with its own appetite, never "version 2 of everything."
    - **Requirements:** a table.
      - Columns: ID · requirement · type (`functional` / `non-functional` / `rule`) · priority · acceptance criteria · source · confidence · status · since.
      - Phrasing: EARS where it fits (`When <trigger>, the <system> shall <response>`, `If <unwanted condition>, then …`), recommended rather than enforced; `lint` flags requirement lines that fit no pattern and have no acceptance criteria. A requirement that changes existing behaviour lists what must keep working (`shall continue to …`).
      - Priority: MoSCoW, Must / Should / Could.
      - Confidence: `sourced` (cites a vault page), `decided` (cites a Decision), `user-stated` (dated), or `assumed` (needs an open question).
      - Status: `active` / `deprecated` / `removed`. `since` is the version it was added in.
    - **Not doing (no-gos):** MoSCoW's "won't have this time," stated so the audit can catch work that builds it anyway.
    - **Rabbit holes:** known risks, each with how it's handled or a link to a spike.
    - **Constraints:** Product Feasibility verdicts and hub principles that apply, cited.
    - **Economics:** a link to the projection with its revision (`[[<projection>]] r4`), never restated figures. Omitted when there's no projection.
    - **Decisions** (`D` IDs): append-only. A reversed decision stays, marked superseded and linked forward. If Team / Org Knowledge Base is active, project-wide decisions may instead be logged in its `Decisions.md` and linked from here.
    - **Open questions** (`Q` IDs): the same structure as Projections' open issues. Fields: `question`, `kind` (`missing` / `weak` / `conflict` / `scope`), `affects` (requirement IDs), `impact`, `next-step` (`ask-user` / `search-web` / `ingest-document` / `run-spike`), `status` (`open` / `answered` / `resolved`), `answer` with citation, `date-answered`. A requirement affected by an open question carries an inline `⚠ CHK-Q004` marker, and the index and the markers must agree.
    - **Epics and coverage:** a Bases/Dataview view of the epics pinned to this PRD, and a coverage table (requirement → epics → tasks → built?) generated from the epics' and tasks' `covers` fields.
    - **Version log:** dated entries with the version, trigger, requirements added, changed, deprecated or removed, and the epic pass result.
- **Epic page (`Epic - <Epic ID> <Name>.md`):** a persistent page that outlives its tasks.
  - **Sharing is within one project only.** An epic belongs to its project and is built once, and it may be pinned to several PRDs in the same project when the work is the same for each. An epic is never shared across projects. A new project's PRD gets its own epics, and an earlier project's related epic (a payment service, say) is linked as **prior related work** for context, never pinned, copied wholesale or edited from the new project.
  - Frontmatter: `type: epic`, `id`, `hub`, `prds` (wikilinks), `prd-pins` (e.g. `PRD - Checkout@2`), `prd-history` (earlier pins it was carried forward from, e.g. `PRD - Checkout@1`), `covers` (requirement IDs), `after` (epic IDs that must finish first, real prerequisites only), `status` (`planned` / `in-progress` / `built` / `done` / `needs-review` / `retired`), `hill` (`unknown` / `figuring-out` / `figured-out` / `building` / `done`), `hill-updated`, `related-prior` (links to other projects' epics, context only).
  - **Priority comes from requirements.** An epic stores none of its own. It inherits, per pinned PRD, the highest priority among the requirements it covers there.
  - Sections:
    - **Goal:** the slice of value it delivers.
    - **Covers:** requirement IDs, by PRD.
    - **Approach:** the "how," where design choices go, with links to spikes.
    - **Rabbit holes and no-gos:** those that apply, linked from the PRDs.
    - **Prior related work:** context links only.
    - **Tasks:** see below.
    - **Hill log:** dated position changes.
    - **Change log:** pin changes, splits, revisions.
  - Epics are checked against INVEST: Independent and Valuable especially, so an epic is a vertical slice, never one layer of the system. Epics named for a layer or a grab-bag ("frontend," "misc," "bugs") are flagged. Splitting or renaming an epic early in the work is normal and is logged, not treated as drift.
  - **Progress is a hill position, not a checkbox percentage**, since task lists grow as the work is understood. An epic in progress whose hill hasn't moved in 14 days gets `#status/at-risk` and shows in `review`'s staleness sweep; splitting a stuck epic is a normal fix.
- **Tasks:** the PRD's `task-detail` chooses the form.
  - **`agent`** (default for software): one page per task, sized to one coding-agent session (roughly a fresh chat and a few hundred changed lines), checked against SMART Criteria for Tasks. The task carries what the agent must act on and links everything else, cited at section level and opened when needed, to save tokens.
    - Frontmatter: `type: prd-task`, `id`, `epic`, `covers`, `after` (task IDs), `status` (`todo` / `in-progress` / `built` / `done` / `blocked`), `built-against`, `optional` (true for nice-to-haves, cut first when the appetite runs short).
    - **Carried in the task:**
      - the goal;
      - 3–6 acceptance checks, each traceable to a requirement's acceptance criteria;
      - files to touch and their current state;
      - what must be preserved;
      - constraints, restated only where the task narrows them;
      - notes passed on from the previous task in the epic;
      - the agent instructions (below).
    - **References, opened on demand:** section-level links (`[[PRD - Checkout#Requirements]]`, a decision, a spike, a Concept, the projection). Each carries a trigger the agent can act on, e.g. "before changing the refund flow, read `CHK-D005`."
    - **Agent instructions:** every task page carries a fixed `## Agent instructions` section, written by `plan-epics`, that the coding agent works from in the hub's `repo`: do the goal and meet every acceptance check; touch only what the task needs and keep what it must preserve; when finished, fill in the Agent record, set `status: built` and `built-against`, and stop. It never sets `status: done`, because the vault agent reviews the work first. If a check can't be met or the task turns out to be wrong, the agent says so in the Agent record and stops at `built` rather than improvising.
    - **Agent record:** written back by the coding agent: what it changed, files, tests run and their results, each acceptance check with how it's met and the evidence (a test, a command's output, a file and line), deviations from the task, and new questions; a new question becomes a PRD open question.
    - **Built vs. done:** the coding agent stops at `built`. The vault agent then runs `review-task`, checking the work against the task's acceptance checks, the acceptance criteria of the requirements it covers, the epic's no-gos and what the task must preserve, using the Agent record and, where it can reach them, the files and test results in the repo. It presents its findings to the user with a recommendation, and the user decides: on their yes the task is marked `done` and the review recorded; otherwise it goes back to `in-progress` with what's missing written into its notes for the next session. A coding agent's word alone never makes a task `done`, and neither does the vault agent's review without the user's yes.
    - **Ready gate:** a task covering a requirement with an open question isn't handed to an agent until the question is answered; other tasks go ahead.
  - **`checklist`** (for a physical project that opts in, or any small PRD): tasks are Tasks-plugin lines in the epic's Tasks section, with `🆔`/`⛔` dependencies. Optional items start with `~`. Epics are organised by area or subsystem, never by trade or person.
  - **Order, in both forms:**
    1. a walking skeleton: the thinnest end-to-end slice touching every backbone epic;
    2. the riskiest unknowns, as spikes where needed;
    3. release slices that deepen each epic;
    4. polish.

    Standalone tasks such as bug fixes may sit outside an epic, marked `standalone`.
- **Vault-first, then close the gaps:** the same rule as Projections. A PRD is written from material already in the vault: the subject page, decision memos, `Opportunities/` evidence, `Feasibility/` spikes, `Projections/` pages, linked sources, and meeting decisions. Anything the vault can't support becomes an open question with a `next-step`, and closing it (ask, search into an `Inbox/` shortlist, ingest on confirmation, run a spike) happens afterwards. No web search happens while a PRD or epic is being written.
- **Projects extension:** applies to core projects with a `prd:` field (`plan-project` asks when a project's topic matches a PRD hub).
  - `plan-project` turns the PRD's pinned epics into milestones, the walking skeleton and release slices into phases, and epic `after` links into `🆔`/`⛔` dependencies.
  - A large project gets its own board through `new-board`, with task pages as its work items.
  - `check-project` adds the PRD's uncovered Musts, open high-impact questions, `needs-review` epics and stalled hills.
  - `close-project` asks to mark the PRD `shipped` and adds a closing version-log line.
- **Review hook:** `Operation: review` lists PRDs with new linked material since `last-audited` (offering `audit-prd`), `needs-review` epics, stalled hills, and `built` tasks waiting for `review-task`.
- **Tags:** `#type/prd`, `#type/prd-hub`, `#type/epic`, `#type/prd-task`.
- **Output template:** the PRD page is itself the deliverable. `Operation: draft`, targeting `Outputs/Product Requirements/`, can render a reader's copy of a PRD version (no internal IDs table clutter, open questions summarised) for people outside the vault.
- **Boundaries addition:**
  - Never write a requirement without a confidence label, or an `assumed` one without an open question.
  - Never change a baselined PRD without a version-log entry, and never edit a snapshot in `Versions/`.
  - Never reuse an ID.
  - Never pin an epic to a draft (`0.x`) or to a PRD in another project.
  - Never mark a task `done` on the coding agent's word alone: it stops at `built`, the vault agent's `review-task` checks every acceptance check and presents its findings, and the task is marked `done` only on the user's yes.
  - `audit-prd` never edits the PRD, epics or tasks.
  - Writing a PRD or epic never performs a web search: gaps become open questions.
- **Independence:** every PRD, epic and task lives under its own project folder in `PRDs/`. Projects never share epics, and this module keeps no board of its own; execution runs on core Projects boards.
- **Archive behavior:** archiving a PRD moves its snapshots with it, and the `Operation: archive` preview names any epic still pinned to another live PRD in the project. That epic stays, with the archived PRD's pin moved to `prd-history`. Archiving a whole project folder takes its hub, PRDs, epics and tasks together. Prior-related-work links from other projects to archived epics get the usual link markers.
- **Dashboard contribution:** a PRDs widget showing each PRD with its project, version, status, open questions, uncovered Musts and days since `last-audited`, plus a list of `needs-review` and at-risk epics. A Bases/Dataview query; no new plugin.
- **Migration note (from 1.x to 2.0):** task pages written before 2.0 have no `## Agent instructions` or `## Review` section, and hubs have no `repo`. Offer to add both sections to tasks that aren't `done` and to ask for each hub's `repo`; leave `done` tasks as they are.
- **Recommended plugins:** Bases/Dataview (coverage and epic views, filter by status, pin or hill), Tasks (for `checklist` tasks and dependencies; already used by core Projects).
- **Operations:** each has its own file; read it before running the operation.
  - `Operation: create-prd` (`ops/create-prd.md`): write a new versioned PRD from vault research, in its project's hub, with stable requirement IDs.
  - `Operation: update-prd` (`ops/update-prd.md`): change a PRD from a cited trigger, as a MINOR or MAJOR version, and flag the epics and tasks it affects.
  - `Operation: plan-epics` (`ops/plan-epics.md`): break a PRD (`1.0` or later) into a story map: the user's activities, epics under them, and agent-ready task pages.
  - `Operation: review-task` (`ops/review-task.md`): check a coding agent's `built` task against its acceptance checks and the PRD, present the findings, and mark it `done` only on the user's yes.
  - `Operation: audit-prd` (`ops/audit-prd.md`): read-only.
- **Other files:** `templates.md`, read before creating any Product Requirements page, or scaffolding the module.
