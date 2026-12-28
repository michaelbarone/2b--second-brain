# 2b — Second Brain

An AI agent–run Obsidian second brain. You add sources, and your agent moves them through Raw → Inbox → Wiki → Outputs as cited, interlinked notes. The framework installs into each vault's `_2b/` folder, and the agent reads only the parts each task needs.

*Written for framework release 5.1.2.*

## What it is

The 2b framework is a set of instructions for an AI agent, installed into an Obsidian vault. You download the release, unpack it into an empty vault, and ask your agent to set it up. The agent asks what the vault is for, writes a short `2b-instructions.md` for that vault, creates the folders and starter pages, and adds small pointer files (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `GEMINI.md`) so any agent tool finds the instructions later.

`2b-instructions.md` stays small (about 15–20 KB) because it holds only what every session needs: the core rules, a list of the modules you enabled with when to use each, and your vault's own settings. The detailed steps for each operation and module live in `_2b/framework/`, and the agent opens a file only when the task in front of it calls for it.

After setup you choose the sources and ask the questions. The agent summarizes, cross-references, keeps the wiki consistent, and tracks work, and it cites a source for every claim. Anything it can't back with a source is marked `unverified`, and speculation stays in one folder set aside for it.

The design suits vaults of hundreds of pages, not millions. At that size the agent can read the whole index and follow links directly.

## What you need

- [Obsidian](https://obsidian.md)
- An AI agent that can read and write files in your vault folder, such as Claude Code, Codex, Cursor or Gemini CLI.
- For the agent to download the framework itself: `curl` (built into current Windows, macOS and Linux) or the GitHub CLI `gh`. Without either, download the release zip by hand.
- Optional but recommended: [git](https://git-scm.com), so you can see and undo what the agent changes. Setup checks for it and offers to set up a repo.
- Optional, if you'll ingest YouTube videos: Python, so the agent can fetch transcripts with the `youtube-transcript-api` library (see Recommended tooling).

## Get started

1. **Create an empty folder** for the new vault and open it in Obsidian as a vault.
2. **Get the framework**, either way:
   - **Let your agent do it:** download `2b-init.md` from the [latest release](https://github.com/michaelbarone/2b--second-brain/releases/latest), put it in the vault folder, start your agent there and tell it: *"Read 2b-init.md and follow it."* The agent downloads the latest release zip (with `gh` or `curl`) to a temporary folder, checks it, and unpacks it into the vault. A copy of `2b-init.md` you saved long ago still installs the newest release.
   - **Do it by hand:** download `2b-framework.zip` from the [latest release](https://github.com/michaelbarone/2b--second-brain/releases/latest) and unzip it into the vault folder. You get a `_2b/` folder and four small pointer files. Start your agent there and tell it: *"Run Operation: init-vault."*

   Don't clone the repository into a vault: a git repository inside your vault's own repository causes problems. The release zip is the supported way in.
3. **Answer the interview.** The agent asks about:
   - **Purpose:** what the vault is for, in your own words.
   - **Modules:** name a recipe (see below) or describe your goal and let the agent suggest one. You confirm the list before anything is built.
   - **Naming:** whether `Outputs/` should have a more specific name, such as `Playbooks/` or `Findings/`. The name is saved in your vault's settings, so later updates and new modules use it too. It can't be changed after setup.
   - **Tone:** how the agent should write.
   - **Digest:** whether you want periodic web news scans, and on which topics.
   - **Module choices:** a few modules ask a question of their own, each with a default: for example whether Personal CRM logs interactions on each contact's page or as separate pages, or which starter projection presets to create. Say "use the defaults" to skip them. Answers are saved in your vault's settings and can be changed later with `Operation: config`.

   The agent then creates the folders, starter pages and page templates for your modules, all from the same templates, so every vault starts the same way.
4. **Install the recommended plugins.** The agent lists which are missing. It can't install plugins itself; do that in Obsidian under Settings → Community plugins → Browse. Everything still works without them, just with fewer features. It also checks for the YouTube transcript library and offers to install it, only if you say yes.
5. **Set up version control.** If the vault isn't a git repo yet, the agent recommends one and offers to create it: `git init`, a `.gitignore` for Obsidian's per-device files, and a first commit. It also gives you the commands to do it yourself, in two copy-and-run sections filled in for your vault: setting up git on your computer (once), and creating this vault's repo, optionally on GitHub. It asks whether a GitHub repo should be public or private. Private is recommended, since a vault usually holds personal notes. You see the commands before anything runs, and again in the setup report, marked done or still to run. A GitHub repo is only created when you say yes to that specific question, and the report states whether one was created, public or private, and its name, which matches the vault folder. The Obsidian Git plugin can commit and push automatically. If the repo has a remote, the agent checks for changes made on your other computers at the start of each session (fetching at most once a day by default) and offers to pull them before it starts work. It never pulls, pushes or commits without your yes. Change how often it fetches with `Operation: config git-check-interval <6 hours | 2 days | off>`.

`_2b/` holds the installed framework (`_2b/framework/`), what the agent has learned about how you like things done (`_2b/memory/`), module settings you've changed from their defaults (`_2b/config/`), the last health check on each of your computers (`_2b/health.json`), and a record of what's installed (`_2b/lock.json`). It's hidden from Obsidian's search and graph by the standard settings, but it's an ordinary folder, so every sync method copies it (Obsidian Sync skips folders starting with a dot, which is why it isn't `.2b/`). Commit it with the rest of the vault if you use git. You can delete `2b-init.md` after setup; setup offers to.

## Update an existing vault

Tell your agent: `Run Operation: check-for-updates`.

If a newer release is out, the agent tells you which version is available and asks whether to update. On your yes it downloads the release, checks every file, and replaces the framework in `_2b/framework/`. Everything your vault owns stays as it is: your pages and templates, your purpose, settings, tone, extensions and memory. Anything new in the release, such as a new page template, is added without touching what you already have. It only asks you about things that need your decision, such as a new setup question for one of your modules. What changed in each release is in the [changelog](https://github.com/michaelbarone/2b--second-brain/blob/main/framework/CHANGELOG.md).

Your own additions to the rules belong in the `## Vault extensions (local)` section of `2b-instructions.md`, one dated line each, tagged with what it extends (e.g. `[module: travel-planning]`). Updates never change that section. Don't edit files in `_2b/framework/`: an update replaces them.

To add a module later, run `Operation: add-use-case`. Every module is already installed, so this just enables it and creates its folders. `Operation: remove-use-case` disables one and leaves its pages where they are.

### Moving a vault from 4.x

A vault built from the old single-file `2b-init.md` (4.x) moves to 5.0 once. Run `Operation: check-for-updates` as usual: it downloads the 5.0 `2b-init.md`, which tells the agent to migrate instead of running the old update. The agent installs `_2b/framework/`, compares your old `2b-instructions.md` with the release it was built from to find your own changes, and asks you about each one: keep it as an extension, keep it as a memory, or drop it because the new version covers it. Then it writes the new, much smaller `2b-instructions.md`. Commit or back up the vault first; the agent offers to.

## Vault memory

The agent keeps what it learns about how you want things done in `_2b/memory/`, one short note per memory: a preference ("summaries for this channel skip the sponsor segment"), a correction, a fact about this vault (which transcript tool you use), or a procedure that worked. It saves one when you say "remember this", and offers to when you correct it. Memory lives in the vault, so every agent tool and every computer sees it, unlike an agent's own built-in memory. `Operation: memory` lists, shows or forgets memories, since the folder is hidden from Obsidian's search. A memory can change how the agent does things by default; it can never loosen a core rule.

## How a vault is organized

Every vault has these folders. Modules add their own on top.

| Folder | What goes there |
|---|---|
| `Raw/` | Original sources, never edited after they're added |
| `Inbox/` | Quick captures, digests and anything waiting for a decision |
| `Assets/` | Images, screenshots and other attachments |
| `Wiki/` | The knowledge layer the agent maintains: `Index.md`, `Log.md`, `Entities/`, `Concepts/`, `Summaries/`, and `Arguments/` for open questions and speculation |
| `Outputs/` | Finished conclusions and deliverables, every claim cited |
| `Projects/` | Kanban boards for tracking real work, one page per project |
| `Routines/` | Recurring jobs and their last-run status; scheduled jobs, one-off triggers (`Triggers.md`) and what unattended runs left for you (`Pending.md`) |
| `Ecosystem.md` | Tools, subscriptions and integrations the vault uses |
| `Dashboard.md` | Optional overview page, built with `Operation: dashboard` |
| `Archived/` | Finished topics moved out of the way, restorable |
| `_2b/` | The installed framework, the vault's memory, settings and health record, and its install record. Hidden from Obsidian's search and graph |

Other conventions:
- Pages link to each other by name.
- Tags follow `#type/*`, `#status/*` and `#topic/*`.
- Dates are always absolute.
- Standard Obsidian settings and graph colors are applied for you, with your confirmation.
- Pages you never want shared can carry `publish: false`. This only matters if you use the Vault Publishing module.
- A page can carry a `visibility` that says who its content may reach: `private` (only you), `contained:<group>` (one standing group), `shared:<context>` (a 1:1 pair, project or team) or `org` (anyone in your organization). Anything the agent writes for other people draws only on pages whose visibility allows that audience, and a page mixing different groups' material counts as private. Groups and contexts, and the channels, documents and trackers your modules read, are listed once in a source registry, changed with `Operation: config sources`. Vault Publishing asks whether an export is public or for your organization, and leaves out labelled pages that audience may not see; unlabelled pages are exported as before.
- Vault Publishing's `Publish Config.md` can list documents under `include-full` that must be exported in full, even from a normally excluded folder such as `Raw/`. An entry can be an exact path, a folder (`Projections/**`) or a partial name (`Projections/*.md`, `Raw/*Franchise*`), and new matching files are picked up on each export. Spreadsheets are exported as markdown tables. A source article exported in full is confirmed once, since it shares someone else's text. The publish run shows likely candidates and records confirmed choices for later exports.

## Operations

Tell your agent `Run Operation: <name>`. `Operation: help` lists what's available in your vault. With command adapters on (asked at setup, or `Operation: config command-adapters on`), each operation is also a command: type `/2b-ingest <url>` in Claude Code, or `$2b-ingest <url>` in Codex.

**Vault setup and updates**

| Operation | What it does |
|---|---|
| `init-vault` | Run once in a new vault to set it up (also repairs a missing or mismatched `_2b/framework/`) |
| `check-for-updates` | Check for a newer release and, on your yes, install it |
| `update-vault` | Install a release (from `check-for-updates`, or a zip you downloaded) |
| `add-use-case` | Enable a module in an existing vault |
| `remove-use-case` | Disable a module; its pages stay |

**Everyday use**

| Operation | What it does |
|---|---|
| `help [module or recipe]` | Module and recipe menu, or the operations available in this vault |
| `config [key or settings name] [path] [value]` | Review or change vault-wide settings: citation rigor, digest topics, and how often to check the git remote for changes. Also shows the output folder's name, which is fixed at setup. For modules with structured settings (lists, schedules, per-person entries), shows each setting with its default and description and changes one at a time, showing the before and after first; you can also just describe the change |
| `health [module \| all] [fix]` | Check that what your modules need works on this computer: Python, packages, connected tools (calendar, chat and so on) and settings files. Problems first, with the fix; repairs only on your yes. Runs after setup, updates and enabling a module |
| `memory [list \| show \| forget]` | Review or correct what the agent has remembered about this vault |
| `ingest <url or file>` | Add a source: saved to Raw, summarized, then linked into the wiki |
| `query <question>` | Answer from the wiki, and save the answer if it's new synthesis |
| `lint` | Check the wiki for broken links, missing tags and other problems |
| `review` | Periodic review of deadlines, stalled items and tools |
| `digest` | Scan the web for news on your topics and put it in Inbox (never added automatically) |
| `check-watchlist <playlist or all>` | Check YouTube watchlists for new videos |
| `check-watchlist back-catalog <channel> [max-size]` | One-off ingest of a channel's existing playlists: small ones in full, larger ones as you choose, confirmed before it starts |
| `draft <Outputs page> <topic>` | Assemble cited claims into a first draft |
| `find-open-questions [scope] [focus]` | Find open, unclear or conflicting points in what's been added |
| `dashboard` | Build or refresh `Dashboard.md` |
| `plan-day` / `close-day` | Morning plan (due items plus one old item resurfaced) and evening log |
| `schedule [setup \| list \| add \| remove]` | Run operations on a schedule or at a set time ("15 minutes before this meeting"). Your computer's own scheduler calls one command every few minutes, which starts the agent only when something is due; `schedule setup` gives you the exact command and an example to paste |
| `run-due` / `pending` | Run what's due now by hand; go through what unattended runs couldn't do on their own (messages to send, edits to shared documents, questions for you) |
| `plan-project [board] <topic>` | Scope a project into milestones and move it to In Progress. For bigger projects it offers milestone dependencies, phases, a budget and a close-out punch list; you only get the ones you accept |
| `new-board <topic>` | Create a separate Projects board (also used to give a large project a board of its own) |
| `check-project <project>` | What's ready next, what's waiting, what's overdue, and how the budget looks |
| `close-project <project>` | Punch list, close-out note, then Done once you confirm |
| `log-cost <project> <amount> <what>` | Add a committed or paid cost to a project's budget |
| `log-work <project> <notes>` | Add a dated progress note and tick off what's done |
| `archive <topic or page>` | Move a finished topic into `Archived/` |
| `restore <archive>` | Bring an archived topic back |
| `delete <archive> [files]` | Permanently delete an archive (asks separately to confirm) |

Modules add their own operations, listed with each module below.

## Modules

Most vaults use one or two. Research, Projections and Professional Base are **base modules**: you never pick them directly, and they're added automatically (with your confirmation) when a module that needs them is chosen.

| Module | Use it for | Operations |
|---|---|---|
| General Wiki | A broad, growing reference with no pipeline attached | — |
| Content Production | A recurring content pipeline (video, newsletter, podcast) with sponsors or collaborators | `new-topic`, `prep-piece`, `update-sponsor`, `analyze-performance` |
| Team / Org Knowledge Base | Shared team memory, including the reasons behind decisions | `compare-sop-to-source` |
| Personal CRM / Relationships | People, interactions and follow-ups | `log-interaction` |
| Meeting Library (formerly Meeting Transcript Ingestion) | A private library of your meetings, synced from calendar and transcript tools and summarized once each, queryable by person, series or project with citations; or full transcripts ingested into the wiki as sources, with decisions and action items pulled out | `sync-meetings`, `meeting-series`, `meetings`, `reject-meeting`, `ingest-meeting` |
| Stand-up Comedy | Writing and performing your own material: premises, versioned bits, sets, stage results | `develop-bit`, `feedback-bit`, `research-bit`, `check-prior-use`, `build-set`, `log-set`, `review-burn`, `review-material` |
| Travel Planning | Planning vacations and road trips, at home or abroad: destinations, routes, stays and activities with cost estimates, dated prep, packing, country checks for international trips, and an itinerary built from your bookings | `plan-trip`, `scout`, `find-routes`, `choose`, `add-booking`, `add-expense`, `build-itinerary`, `pack`, `check-trip`, `trip-brief`, `log-trip` |
| Physical Projects | Renovations, sheds and garages, vehicle restorations, woodworking, landscaping and moves, as ordinary projects with extras: pages for each home, vehicle or yard that outlive projects, project-type profiles, local rules researched for your area, materials and parts lists, bids, and maintenance hand-off | `add-property`, `check-local`, `weigh-options`, `add-bid`, `compare-bids`, `redate`, plus extra steps in the core project operations |
| Vault Publishing | Sharing a vault with people who can't open it: exports a dated, self-contained set of files for a Gemini Notebook (formerly NotebookLM), with citations linking to the original sources and a reference page saying what was left out. `include-full` entries (exact paths, folders or partial names) keep selected core documents, sources and projections complete, even under excluded folders such as `Raw/`. You upload the files and share the notebook yourself. Works alongside any other module | `publish`, `publish setup` |

**Professional modules** (each adds Professional Base, Personal CRM and Meeting Library). The easiest start is the **Work / Professional** recipe: tick the options you need (meeting prep and wraps, 1:1s and people, follow-up tracking, shared team pages), and the guided `work-setup` gets the vault working the same day:

| Module | Use it for | Operations |
|---|---|---|
| Meeting Cadence | Prep, a pre-meeting check and a wrap for 1:1s (yours and your manager's), standing groups, project meetings and team ceremonies: records made ready with goals and open items carried, proposals you approve, private briefings | `prep-meetings`, `next-meeting`, `wrap-meetings`, `wrap-review`, `agent-guide` |
| Follow-up Tracker | Your private list of what you'll do, need to raise, are waiting on or should know, from meetings, chat, reminders and watched documents, with threads and evidence-backed "looks done" | `update-tracker`, `tracker`, `threads` |
| People Management | A private history of each person you manage and of your own career, from your 1:1s: flags, summaries, upward points, feedback and development plan drafts, and review prep by your company's rubric (never a rating). Adds Meeting Cadence | `person-history`, `person-summary`, `upward-points`, `person-note`, `people-draft`, `review-prep`, `backfill-timeline` |

Professional Base keeps person pages at work complete: identifiers across email, chat and tracker, roles, working hours and time off, manager and report links, joiners and leavers (`person-add`, `person-remove`, `person-review`), and role pages with each role's core responsibilities and a change log (`role`). It also holds the shared 1:1 documents and the guidance for feedback, review preparation and other outputs about people that the professional modules use.

**Research modules** (each adds Research, a shared citation system and source list):

| Module | Use it for | Operations |
|---|---|---|
| Academic Paper | Papers, theses and other work that must pass a citation check | — |
| Competitive Intelligence | Tracking how competitors, products or markets change over time | `research-competitor` |
| Product Discovery / Decision-Making | Deciding what to build, from evidence | `score-idea` |
| Product Feasibility | Time-boxed investigations of whether something can be built | `run-spike` |
| Product Requirements | Turning a decision to build into versioned requirements documents (PRDs), broken into epics and tasks a coding agent can work from, and checked again when new research or decisions arrive. Each task tells the coding agent to report evidence for every acceptance check and stop at `built`; the vault agent then reviews the work against the task and the PRD and shows you its findings, and you approve marking it `done`. Each project gets its own folder; its epics can serve several of its PRDs and stay linked across minor changes. Software and product first; a physical project can opt in with simple checklist tasks | `create-prd`, `update-prd`, `plan-epics`, `review-task`, `audit-prd` |
| Opportunity Cost / Options Comparison | Comparing options, including what each choice rules out | `compare-options` |
| Due Diligence | Checking a business, investment or acquisition before a go/no-go decision | `raise-issue`, `resolve-issue`, `build-model` |
| Investment Strategy | Building, testing and grading your own investing rules for stocks, ETFs, crypto and, optionally, options. Ideas from sources are staged as numbered candidates before they become rules, and strategies are organized by holding period and long or short | `set-profile`, `build-policy`, `import-holdings`, `check-portfolio`, `define-rule`, `add-indicator`, `ingest-backtest`, `import-trades`, `grade-rule`, `review-rules`, `build-rulebook` |

Due Diligence, Opportunity Cost / Options Comparison and Product Discovery / Decision-Making also add **Projections**, which builds month-by-month cost and revenue forecasts (`build-projection`, `update-projection`, `audit-projection`). Every assumption is labeled by how well it's supported, every update says what prompted it, and a projection marked as backing a go/no-go decision says plainly when it isn't solid enough yet. `audit-projection` checks a projection against anything new in the vault without changing it.

Research modules each set a **citation rigor** level: `strict` (every claim cites a source and the exact location in it), `standard` (every claim cites a source) or `light` (citations recommended). If you use several, the vault uses the strictest.

Research also treats two kinds of source with care. A vendor's own page, a press release or a company's own plan shows what that party says; a claim that people want something or that it works at scale needs an independent source. A source whose facts change often, such as pricing or API documentation, can be given a re-check interval (`recheck-after`), and the agent captures it again before relying on it once that time has passed.

## Recipes

Recipes are common module combinations. Name one during setup, for example "set this up for academic research", or describe your goal and the agent will suggest the closest match. You can add or remove modules from any recipe.

| Recipe | Modules | Optional additions |
|---|---|---|
| General Knowledge Base | General Wiki | — |
| Academic Research | Academic Paper | — |
| Team / Org Knowledge Base + Meetings | Team / Org Knowledge Base, Meeting Library | Personal CRM |
| Content Creator Operations | Content Production, Competitive Intelligence | Personal CRM |
| Competitive / Market Watch | Competitive Intelligence | — |
| Product Strategy & Roadmap Decisions | Product Discovery, Product Feasibility, Opportunity Cost | Competitive Intelligence, Product Requirements |
| Investment / Deal Due Diligence | Due Diligence, Meeting Library | Product Feasibility, Opportunity Cost, Personal CRM |
| Personal CRM / Relationship-First | Personal CRM | Meeting Library |
| Comedy Writer / Performer | Stand-up Comedy | Content Production, Personal CRM |
| Investor / Trader Strategy Development | Investment Strategy | Due Diligence, Competitive Intelligence, Opportunity Cost |
| Travel Planner | Travel Planning | Opportunity Cost, Personal CRM |
| Home & Physical Projects | Physical Projects | Opportunity Cost, Personal CRM |

## Recommended plugins

- **Bases** (built into Obsidian) or **Dataview**: live filtered lists and dashboards
- **Kanban**: shows `Projects/` boards as boards
- **Tasks**: due dates, repeating items and dependencies ("blocked until") on project milestones
- **Tasks Calendar Wrapper**: calendar view of those due dates

Modules may recommend more, for example PDF++ and a web clipper for research modules. The agent gives you the full list during setup.

## Recommended tooling

- **youtube-transcript-api** (Python library, not an Obsidian plugin): fetches YouTube captions without a browser or login, so video ingests and watchlist checks get the full transcript. The agent offers to install it with `python -m pip install --user youtube-transcript-api`, during setup or the first time you ingest a video, and only installs it if you say yes. It never installs anything into the vault folder. Without it, the agent tries a browser and then asks you to paste the transcript.
  - It's unofficial and can stop working when YouTube changes.
  - YouTube often blocks it on cloud servers; home connections usually work.
  - Auto-generated captions mishear names, acronyms and numbers, so the agent notes which captions were auto-generated.
  - Transcripts are saved in 30-second paragraphs, each starting with its timestamp, so claims can be cited to the moment they're made.
  - Fetches are spaced out (10 seconds apart by default). If YouTube blocks them partway through a run, the agent waits and retries, then records which videos are still pending and picks them up on the next run.

## Cheaper ingests and searches (subagents)

Reading a long transcript and writing pages from it is bulk work, so the agent hands it to a subagent on a smaller model at low effort, and gets back a short report. Your main session never holds the transcript, which saves usage on every later turn too. Searches that need more than a quick look go to a second kind of subagent, the searcher, which only reads: it returns its pick or list with the evidence, and several can run at once.

- **Claude Code** uses `.claude/agents/2b-ingester.md` (Sonnet, low effort) and `.claude/agents/2b-searcher.md` (Sonnet, medium effort). **Codex** uses `.codex/agents/2b_ingester.toml` and `.codex/agents/2b_searcher.toml` (gpt-5.4-mini, low and medium effort). Setup and updates add all four files.
- **Change the model or effort** by editing those files. Updates keep your choice and replace only the agent's instructions.
- **Other agent tools,** or a tool with subagents turned off, do the same steps in the main session. Nothing breaks; it just costs more. To save usage there, run a batch of ingests in a separate session switched to a smaller model.

## Tips

- **Ingest regularly.** The wiki only grows if sources move out of `Inbox/`.
- **Use more than one vault** if you have unrelated purposes, such as a personal knowledge base and a work vault. Each vault has its own instructions, so an agent only reads the one you point it at.
- **Tell the agent what to remember.** "Remember that I want…" saves a vault memory that every agent and computer will see. `Operation: memory` shows what's saved.
- **Check the Projects board.** Anything waiting on a decision gets a card there, so nothing is lost in `Inbox/`.
- **Keep small projects small.** A project can be just a goal and a checklist. Add dependencies, phases or a budget only when the work needs them. Park a project on purpose with a resume date (`status: paused`) so reviews don't nag about it.
- **Say how hard to look.** Every search is a quick check, a confirmed answer or an exhaustive one. Each operation picks a sensible default, and "quick check", "make sure" or "be thorough" changes it. When the agent has to pick one thing out of several, such as a person's YouTube channel among others with the same name, it doesn't take the first hit: it weighs the candidates against what the vault already knows about the person (links from their own site count most), says why it rejected the others, and asks you when two are too close to call. A confirmed pick is saved on the person's page, under `## Identities`, so the next search starts from it.
- **"Nothing found" means "nothing found in what was checked."** Before the agent reports that a web search came up empty, it tries several different queries (more when "nothing" is itself the answer, such as checking whether something has been done before), opens the most promising results, and then lists what it searched and what it couldn't reach. It stops when it finds the answer or when new queries stop turning up anything new, and it asks before going past its limit. If you know a page it missed, give it the link. It will use the page and say which search would have caught it.
- **Research what's local.** Permits, local rules, prices, deposit norms and weather depend on where you are. The agent lists them as research steps for your project instead of guessing.
- **Daily shows and newsletters date quickly.** For a source you follow issue by issue, each summary keeps the dated view ("as of" a date) apart from the methods that last. A newer view replaces an older one without deleting it.
- **Working on more than one computer?** Put the vault on a git remote. The agent then tells you when another computer has pushed changes this one doesn't have, and offers to pull them before editing, so you don't end up with conflicting copies.
- **Speculation goes in `Wiki/Arguments/`.** Ideas move to `Outputs/` only once they're backed by sources.
