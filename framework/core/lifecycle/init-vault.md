---
name: init-vault
kind: lifecycle
load-before: Operation: init-vault; the repair step
---

# Operation: init-vault

Sets up a vault once the framework has been unpacked into `_2b/framework/` (by the install file `2b-init.md`, or by hand from the release zip). Also holds the **repair** step, at the end.

## 0. Before starting

- **`_2b/framework/manifest.json` must exist.** If it doesn't, the framework isn't installed: point the user to `2b-init.md` or the release zip and stop.
- **Already set up?** If `2b-instructions.md` exists with a `2b framework release` header line, this vault is initialized: say so and offer `add-use-case`, `update-vault` or the repair step instead. If it exists with a `## Generator versions` section, it's a 4.x vault: run `core/lifecycle/migrate.md` instead.
- Read `core/lifecycle/instructions-file.md`, which defines every file this operation writes.
- Anything already in the vault folder besides `_2b/`, `.obsidian/`, the install file, the stub files and an Obsidian `Welcome.md` is the user's: list it, and never move or overwrite it. `.obsidian/` holds Obsidian's settings (it exists as soon as the folder is opened as a vault); only the standard-files step in Scaffold changes it, as `core/ops/standard-files.md` describes.

## 1. Interview

Ask the user, in plain language — do not dump this as a raw checklist:

1. **Purpose** — what is this vault for? (Free text. Goes in `## Purpose`.)
2. **Modules** — `Projects/` (work planning) is core and needs no selection. Two entry paths, either is fine:
   - **The user names a recipe directly** ("set this up for X") — see the Recipes in `core/catalog.md`. Offer that recipe's module set (core members + any optional add-ons) for confirmation.
   - **The user describes their purpose in free text instead** (the answer to question 1 above, or more detail given here) — compare it against every Recipe in `core/catalog.md` for a match or partial match, and lead with the closest one as a starting point rather than composing a module list from scratch each time; this is what keeps module recommendations consistent across separate `init-vault` runs given a similar stated purpose. If no recipe is a reasonable match, fall back to walking the catalog's module list one module at a time and building the list from there — forcing a poor-fit recipe is worse than admitting none fits. Recommend "General Wiki alone" (also named as a Recipe) if the purpose sounds broad/exploratory rather than tied to one of the other named shapes.
   - **A recipe with options** (`core/catalog.md`, Recipes): show its options as checkboxes with their defaults, each with what it covers; the ticked ones give the module list, and the recipe's proposed `## Vault config` defaults are shown with it.
   - **Either way, the resulting module list is always shown to the user for confirmation/editing before anything is written** — a recipe (or a from-scratch list) is a starting point, never an unconfirmed final answer. Adding, dropping, or swapping a module from a recipe's default set is expected, not a deviation to talk the user out of.
   - **Base + flavor modules:** Research and Projections are **base modules** — never selected on their own, only pulled in automatically when a **flavor** that needs them is picked (see each flavor's `requires` field in its `module.md` frontmatter — every Research-requiring flavor needs Research; Due Diligence, Opportunity Cost/Options Comparison, and Product Discovery/Decision-Making also need Projections). Resolve requirements **transitively**: Projections itself requires Research, so follow each `**Requires:**` chain to the end. If the user picks a flavor, confirm every required base is being added too rather than silently including it — a user should see "Due Diligence (needs Research, which does X, and Projections, which does Y) — include all three?" not just end up with bases active unexplained.
   - **Explain the citation-rigor dial** briefly when any Research-requiring flavor is picked: each flavor declares its own tier (`strict`/`standard`/`light`, see `core/ops/config.md`), and if more than one such flavor is selected, the vault runs at the *strictest* of them — say plainly what that resolves to for this vault's specific selection before moving on, so the user isn't surprised by it later. This is a real point of onboarding complexity worth spelling out, not a footnote.
   - **Explain shared vs. per-flavor storage:** all Research-requiring flavors share one `Sources/`/`Bibliography.md` pool; each flavor's own deliverables live in their own path under the output folder (`Outputs/` unless renamed in question 3; e.g. `Outputs/Academic Paper/`, `Outputs/Competitive Intelligence/`) so stacking flavors never blends their outputs together.
3. **Naming** — does `Outputs/` need a more specific name for this vault (e.g. "Findings", "Playbooks", "Deliverables", "Recommendations")? The name is recorded as `output-folder` in `## Vault config`, and every `Outputs/` path in framework files means that folder, now and after updates; say that it can't be changed after setup. Other core folders keep their names, since the standard files and several operations depend on them.
4. **Tone** — how should the agent sound when maintaining this vault? (Goes in `## Style`.)
5. **Digest** — ask whether they want `digest`, a periodic scan of web news on chosen topics into `Inbox/` (default: no). If yes, which topics? (Goes in `## Vault config` as `digest-topics`.)
6. **Module setup questions** — for each module being enabled, ask the questions in its `setup` frontmatter (see `core/lifecycle/instructions-file.md`, Module setup questions), grouped by module, each with its default named. Skip any the purpose already answers and say what was assumed; "use the defaults" answers them all.
7. **Command adapters** — offer `/2b-<operation>` commands for the user's agents (Claude Code, Codex), typed like any other command: `/2b-ingest <url>` instead of `Run Operation: ingest <url>`. On by default when a recipe sets it, otherwise ask (default: on if the vault has `CLAUDE.md` or `AGENTS.md`). Goes in `## Vault config` as `command-adapters: on | off`; see `core/ops/standard-files.md`, Command adapters.

A recipe's proposed defaults (step 2) stand in for the matching questions in steps 6 and 7: show them as the answers, changeable like any other.

## 2. Write the instructions file and lock file

1. **Resolve the module list:** add every module a chosen module `requires`, following each chain to the end (Projections itself requires Research), each once. The user confirmed these in the Interview.
2. **Write `2b-instructions.md`** in the layout `core/lifecycle/instructions-file.md` gives: the header lines (release from `manifest.json`, enabled slugs, the release zip link), `## Purpose`, the kernel region (`core/kernel.md` without its frontmatter), the module-index region (one entry per enabled module, bases first), `## Vault config`, an empty `## Vault extensions (local)` with its note, an empty `## Vault memory` with its note, and `## Style`.
3. **`## Vault config`:** `citation-rigor` if any enabled module declares one (the strictest declared, see `core/ops/config.md`), `output-folder` if the user renamed `Outputs/`, `digest-topics` if given, `command-adapters`, the recipe's options key with the ticked options (e.g. `work-options: meetings, one-on-ones, follow-ups`) when the recipe has options, and one line per module setup answer (`<key>: <answer>`, including answers left at their default, so the choice is visible). Leave out keys that don't apply.
4. **Write `_2b/lock.json`:** release, core version, today's date, enabled slugs, each enabled module's version, the `files` map copied from `manifest.json`, an empty `standard-files` map (filled in step 3), and one `history` entry.
5. **Create `_2b/memory/`** with an empty `.gitkeep`, so git keeps the folder.
6. **Write the agent stub files** (`CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `GEMINI.md`) from `instructions-file.md`, replacing the "not set up yet" stubs that came with the zip. Ask whether any other tool's file should be added. `AGENTS.md` already covers Codex.

Modules stay independent when several are enabled: no module's board, log or tracker merges into another's. If two enabled modules claim the same file path or page name, that's a defect in the framework: flag it rather than merging or picking one.

## 3. Scaffold

Create exactly the following, reading `core/templates.md` and every enabled module's `templates.md` first (some modules add fields to core templates or to a required module's templates). Write every `Outputs/` path with the vault's `output-folder`. Create nothing else: other folders and pages appear when an operation first needs them (`Archived/` with the first archive, `Routines/Watchlists.md` with the first `check-watchlist`, `Dashboard.md` with `Operation: dashboard`).

1. **Core folders:** `Raw/`, `Inbox/`, `Assets/`, `Wiki/Entities/`, `Wiki/Concepts/`, `Wiki/Summaries/`, `Wiki/Arguments/`, `Outputs/`, `Projects/Board-Tasks/`, `Routines/`.
2. **Starter pages** from `core/templates.md`: `Wiki/Index.md` (a section per enabled module that keeps pages), `Wiki/Log.md` (with the init-vault line already in it), `Ecosystem.md`, `Projects/Board.md`, `Projects/Directory.md`.
3. **Core templates** from `core/templates.md`, with any fields enabled modules add to them (see that file's rules): `Wiki/Entities/_Template.md`, `Wiki/Concepts/_Template.md`, `Wiki/Summaries/_Template.md`, `Wiki/Arguments/_Template.md`, `Raw/_Template.md`, `Outputs/_Template.md`, `Projects/Board-Tasks/_Template.md`.
4. **Each enabled module,** in module-index order: read its `module.md`, then create its `folders`, the folders its setup answers add, and every page listed in its `scaffold` frontmatter (plus pages its setup answers add), each from the template its `templates.md` gives for that path. A module with no `scaffold` creates folders only.
5. **`.gitkeep`** in every folder created above that is still empty, so git keeps it.
6. **Standard files** from `standard-files/` (see `core/ops/standard-files.md`). The targets usually exist already, since Obsidian creates `.obsidian/app.json` and `graph.json` when the folder is opened as a vault: follow that file's ask-and-confirm path for an existing target. The delegation agent files (`.claude/agents/`, `.codex/agents/`) are normally new and are written as given. Record each outcome in `_2b/lock.json`.

## 4. Remove the install file

If `2b-init.md` (the install file) is in the vault root, offer to delete it now, before the first commit, so it never enters the history: everything it did is now in `_2b/`, and `check-for-updates` gets later releases. Keep it if the user prefers; the standard app settings hide it from search.

## 5. Recommend plugins and tooling

1. Build one consolidated plugin list: the core recommendations in `core/ops/tooling.md` (Bases/Dataview/Kanban/Tasks/Tasks Calendar Wrapper) plus the "Recommended plugins" line from each enabled module's `module.md`.
2. Check what's actually there: read whichever of `.obsidian/community-plugins.json`, `.obsidian/plugins/` and `.obsidian/core-plugins.json` exist, and mark each recommended plugin present/enabled, present/disabled, or missing. If none exist, every community plugin is missing.
3. Report the consolidated list either way, with a one-line purpose per plugin and, for anything missing, the manual install path: Settings → Community plugins → Browse → search by name → Install → Enable. Note plainly that Claude cannot install or enable a plugin itself — that step is the user's, inside Obsidian.
4. Browser-extension tools (e.g. a web clipper) never appear in `.obsidian/` — recommend them, but don't claim to have verified their presence.
5. Missing plugins are never blocking: every module works in degraded form without them (a Kanban board can be a plain checklist; Bases/Dataview-less filtering just means manually maintained lists a while longer).
6. **Tooling** (see `core/ops/tooling.md`): this isn't an Obsidian plugin, so report it separately. Check whether `youtube-transcript-api` is installed and say what it's for: video transcripts without a browser. If it's missing, offer to install it now, on the user's yes only, and say it will otherwise be offered again the first time a YouTube video is ingested. If it's installed, or the user installs it, add its row to `Ecosystem.md`. Declining is fine; video ingests then use the browser and paste fallbacks.

## 6. Recommend version control

First, so the first commit holds the whole setup: with `command-adapters: on`, write the adapters (`adapters.py write`, `core/ops/standard-files.md`), then run `Operation: health` (`core/ops/health.md`), which writes `_2b/health.json`. Keep its result for the Report.


1. Check whether the vault is already under git: a `.git` folder in the vault root, or `git rev-parse --is-inside-work-tree` succeeding there (the vault may sit inside a larger repo). If git itself isn't installed, say so and treat the vault as having no repo.
2. **If a repo exists,** say so in one line. If it has a remote, add one more: at the start of each session the agent checks whether the remote has changes this copy doesn't, at most once a day by default, and offers to pull them (see `core/ops/remote-sync-check.md`; `Operation: config git-check-interval` changes how often, or `off`). Then move on.
3. **If not, recommend setting one up**, with the reason in plain terms: every change the agent makes to the vault becomes a reviewable, undoable history. Without it, an unwanted edit can only be undone from a sync service's file history, if there is one, and deleted files can't be recovered (see `Operation: delete`). Then:
   - **Ask whether the repo should be public or private**, if they want it on GitHub or another host. Recommend private: a vault usually holds personal notes, contacts and drafts, and a public repo publishes all of it. A public repo suits only a vault meant to be shared. Keeping it local-only, with no remote, is also fine.
   - **Then show the commands, always, before running anything:** both sections from item 4 below, filled in. This is required even if the user wants the agent to do it all, and even if they already said yes earlier. The user should see exactly what will run, and keep a copy to repeat it on another vault or computer.
   - Then offer to run them. On a yes: run Section 2's lines up to the first commit, as shown (an agent tool may add its own attribution line to the commit message). The first commit includes the setup line already in `Wiki/Log.md`. Never do this without the user's yes. Creating a remote and pushing publishes the vault's contents, so do that only on its own yes, asked as a separate question after the commands are shown, naming the visibility, the repo name and the account, e.g. "Create a **private** GitHub repo named `2b-my-vault` under `sam` and push the vault to it now?" Saying earlier that they want a private repo answers the visibility question; it is not that yes. Section 1's install and sign-in lines are the user's to run, since they need their account or an installer prompt.
4. Give the commands as two separate sections, each a fenced block of exact lines the user can copy and run in order. Fill in every value before showing them: the vault's absolute path, the repo name (the name of the vault's root folder, the current directory, with each space or other character GitHub doesn't allow in a repo name turned into a hyphen; GitHub allows letters, digits, `-`, `_` and `.`; use a name the user gives instead, if they give one), the visibility they chose, and their GitHub username if known (`gh api user --jq .login`, or ask). The blocks the user sees contain no `<placeholders>` except their name and email, if git doesn't already have them. Show only the shell syntax that matches their system; the PowerShell form is given where it differs. Put a one-line comment above each group of lines saying what it does.

   **Section 1 — Set up git on this computer** (once per computer, not per vault). Check what's already in place first (`git --version`, `git config --global user.name`, `git config --global user.email`, `gh --version`) and leave out lines that are already done; if everything is, say so and skip this section.
   ```
   # Install git (Windows / macOS; on Linux use the distro's package manager)
   winget install Git.Git
   brew install git
   # Tell git who you are; this labels every commit
   git config --global user.name "<Your Name>"
   git config --global user.email "<you@example.com>"
   # Optional, only for putting the vault on GitHub: install and sign in to the GitHub CLI
   winget install GitHub.cli
   brew install gh
   gh auth login
   ```

   **Section 2 — Initialize this vault's repo.** Example filled in for a vault at `C:\Users\sam\Documents\My Vault`, chosen private:
   ```
   # Go to the vault
   cd "C:\Users\sam\Documents\My Vault"
   # Create the repo, with main as the branch name
   git init -b main
   # Keep per-device Obsidian files out of the history (bash / zsh)
   printf '.obsidian/workspace.json\n.obsidian/workspace-mobile.json\n.trash/\n__pycache__/\n' >> .gitignore
   # (same line in PowerShell)
   Add-Content .gitignore ".obsidian/workspace.json", ".obsidian/workspace-mobile.json", ".trash/", "__pycache__/"
   # Save the first snapshot of the vault
   git add -A
   git commit -m "Initial vault scaffold"
   # Optional: create the private GitHub repo and upload the vault (use --public if chosen)
   gh repo create My-Vault --private --source=. --remote=origin --push
   ```
   Without the GitHub CLI, replace the last line with: create an empty repo named `My-Vault` on github.com, choosing Private or Public there, then run
   ```
   git remote add origin https://github.com/sam/My-Vault.git
   git push -u origin main
   ```
   If the vault already has a `.gitignore`, the `.gitignore` line adds only the entries it's missing. Leave the GitHub lines out entirely if the user wants the repo local-only.

   After the blocks, add briefly: day to day, `git add -A`, `git commit -m "What changed"` and `git push` (if there's a remote) save and upload changes; `git log` shows the history; `git restore <file>` undoes an uncommitted change to a file. The Obsidian Git community plugin can commit and push on a schedule from inside Obsidian. With a remote, the agent also checks for changes made on other computers at the start of each session and offers to pull them (see `core/ops/remote-sync-check.md`). A repo's visibility can be changed later in its settings on GitHub, but anything that was public may already have been copied.
5. The `.gitignore` entries — per-device Obsidian state that changes constantly and shouldn't be versioned, and Python's cache folders (the framework's scripts don't write them, but an older copy or another tool may):
   ```
   .obsidian/workspace.json
   .obsidian/workspace-mobile.json
   .trash/
   __pycache__/
   ```
   If a `.gitignore` already exists, add only the lines it's missing, on confirmation.
6. Not blocking: declining is fine, and every operation works without git.

## 7. Report

Include the health result from step 6: its problems, if any, and which Python command this machine uses. Then summarize what was created and where: the enabled modules (and which were added as required bases), the vault config, the folders and starter pages, the standard files and what was decided for each, and the plugin and tooling list. Say that the framework lives in `_2b/` (excluded from Obsidian search and the graph), that `2b-instructions.md` is the file every agent reads first, and how to get updates (`Operation: check-for-updates`). Mention `Operation: help` for what's available, and that the agent will remember preferences in `_2b/memory/` when asked.

**Version control in the Report:** start with a plain statement of what was created, never folded into other text. If a hosted repo was created, say so in its own line with the visibility in bold, the repo name, the account and the URL, e.g. "Created a **private** GitHub repo `2b-my-vault` under `sam`: https://github.com/sam/2b-my-vault. The first commit is pushed." State that the name matches the vault folder, or, if it doesn't, why (the user chose another name, or characters GitHub doesn't allow were turned into hyphens). If only a local repo was created, say that no remote exists. Then, unless the vault already had a repo before `init-vault` started, the Report includes both command sections from step 6 again, filled in, in full fenced blocks. Section 1 is shown only if any of its lines were needed. Label each line or group as **done** (the agent ran it, with the result, such as the repo URL) or **to run** (still the user's). A one-sentence summary such as "the repo is set up" never replaces the blocks. This holds whether the agent ran everything, some of it, or none of it, so the user always leaves with the exact steps for this vault. `_2b/` is committed with the rest of the vault. Do not touch anything outside the target vault path.

**A recipe's first step:** when the recipe names one (e.g. `work-setup`), offer it last, saying what it sets up and that it can stop and resume; later is fine.

The setup is already in `Wiki/Log.md` (Scaffold step 2). If anything changed after the first commit, say so and offer a follow-up commit, on the user's yes.

## Repair

Run when `_2b/framework/` is missing, incomplete, or a different release from the one named in the header of `2b-instructions.md` (the kernel's session-start framework check offers it), or when `_2b/lock.json` is missing.

1. Read the release and enabled modules from the header of `2b-instructions.md`.
2. Say what's wrong and what repair will do. Nothing changes without the user's yes.
3. Get that release's zip the way the install file does (to a temporary folder outside the vault, with `gh release download` or `curl`, never a web-fetch tool that summarizes pages; or the user downloads it), check every file against its `manifest.json`, and copy its `_2b/framework/` folder over the vault's. If `_2b/framework/` held a different release, say which, and suggest `update-vault` afterward instead of silently changing releases.
4. If `_2b/lock.json` is missing, rebuild it from the header and the manifest (no standard-file decisions; they'll be asked again on the next update).
5. Regenerate the marked regions of `2b-instructions.md` only if they don't match the release (follow `instructions-file.md` for any edits found inside them). Never touch `_2b/memory/` or the vault-owned sections.
6. Append to `Wiki/Log.md`.
