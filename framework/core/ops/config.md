---
name: config
kind: core-op
load-before: Operation: config; any change to ## Vault config or to a file in _2b/config/; resolving citation-rigor
commands:
  - {"name": "config", "args": "[key or settings name] [setting path] [new value]", "description": "Review or change this vault's settings: Vault config lines and central settings files"}
---

# Vault config and Operation: config

## Citation-rigor dial

Not every module needs the same citation discipline — a competitor-timeline entry and a thesis claim don't carry the same evidentiary bar. Rather than each research-oriented module hard-coding its own citation mechanic, the Research base module (`modules/research/`) and every flavor that requires it each declare a **citation-rigor tier**, resolved once per vault into a single active setting:

- **`strict`** — atomic-claim + dual-link discipline: one claim per sentence, each carrying both a Source Note link and a pinpoint in-link (block reference, timestamp, or PDF++ page/highlight). Lint-enforced — a claim with only one of the two links is a lint failure, not a style note.
- **`standard`** — a citation is required on every claim, but no mandatory pinpoint in-link. A bare link to the source page is sufficient.
- **`light`** — citation recommended, not lint-enforced.

**Resolution: per-vault, strictest-active-flavor-wins.** When multiple flavors requiring Research are active at once, the vault's single resolved `citation-rigor` setting is the strictest tier declared by any of them — never "whichever was added last," and never silently loosened when a looser flavor is added later. This is computed automatically at `init-vault` time (from the flavors selected in the Interview) and recomputed — shown as a proposed change, never silently applied — whenever `Operation: add-use-case` activates a new flavor.

The resolved value lives in the vault's `## Vault config` section (below) and is read by `lint` (to decide whether the strict-tier checks apply), `draft` (to decide how heavily an output's claims need sourcing), and any flavor's own Boundaries that reference "the active rigor tier."

## Vault config (how it works)

A small, structured section in every initialized vault's `2b-instructions.md`, holding resolved cross-module settings — distinct from `_2b/lock.json` (which records what the vault was installed *from*, not what it's configured to *do*):

```
## Vault config
- citation-rigor: <resolved tier>
- git-check-interval: <how often to fetch from the remote, e.g. 6 hours, 1 day, 3 days, or off>
- output-folder: <the output layer's folder name, written only when init-vault renamed Outputs/>
- digest-topics: <what Operation: digest scans for, written only if the user wants digest>
- command-adapters: <on or off: generate /2b-<operation> commands for the vault's agents>
- command-adapter-agents: <claude-code, codex; written only when it differs from the agents whose pointer file the vault has>
- <recipe options key>: <ticked options>   (e.g. work-options: meetings, one-on-ones, follow-ups; only for a recipe with options)
- <module setup key>: <answer>   (one per enabled module's setup question)
```

**Module setup answers** (`crm-log`, `research-sources`, …) are defined by each module's `setup` frontmatter (see `core/lifecycle/instructions-file.md`, Module setup questions). The module's text reads its answer from here; a missing key means the question's default.

`init-vault` writes this section for the first time, computed from the enabled modules. `citation-rigor` is present only if a Research-requiring flavor was selected. `git-check-interval` is written only when the user sets it; a missing key means the default, `1 day` (see `core/ops/remote-sync-check.md`). `output-folder` is written only when the user renames `Outputs/` in the Interview; a missing key means `Outputs`. `digest-topics` is written only if the user wants `Operation: digest`. A vault with none of these has no section until `Operation: config` first sets a value, which creates it. `Operation: config` (below) is the only supported way to review or change it afterward (`output-folder` can be reviewed but not changed) — never hand-edit this section directly, so `Wiki/Log.md` always has a record of who changed what and why. One-line vault settings belong in this section. Structured settings a module or core feature needs (lists, nested values, per-person entries) go in `_2b/config/` (see Central settings below); both are changed only through `Operation: config`, or by hand, and every change through the operation is logged.

**`output-folder`** is set once, by `init-vault`, and never changed afterward: renaming the folder later would mean moving files and fixing every saved path that names it (restore indexes in `Archived/`, Vault Publishing's config entries, custom graph color groups). Framework files always say `Outputs/`; they're never rewritten with the vault's name. In a vault with an `output-folder`, read every framework mention of the output layer as that folder, and whenever an operation writes a path, page name or text into the vault:
- Replace the folder name `Outputs/`, including inside longer paths (`Outputs/Product Discovery/` becomes `Findings/Product Discovery/`), and the capitalized word `Outputs` where it names the layer (an Outputs page, this flavor's Outputs path, `draft <Outputs page>`).
- Fix the grammar around it: "an Outputs page" becomes "a Findings page".
- Never replace it inside a standard file's content, inside `_2b/framework/`, inside version lines or changelog text, or in the lowercase words output, outputs or findings. The standard graph colors already match `Outputs/`, `Findings/`, `Playbooks/`, `Deliverables/` and `Recommendations/`. A name outside those gets no color from the standard file; `init-vault` may offer the user a custom color group for it, kept ahead of the standard groups (see `core/ops/standard-files.md`).

## Central settings (`_2b/config/`)

Structured settings live in JSON files in `_2b/config/`, one per module that declares `config: true` in its frontmatter (`_2b/config/<slug>.json`), plus shared files a core feature or base module declares (`_2b/config/<name>.json`).

- **Schemas:** a module's settings are described by `modules/<slug>/config.schema.json`; a shared file's by `core/config/<name>.schema.json` (or the base module's folder). Each setting has a `description`, which is how its meaning is shown (JSON has no comments), and usually a `default`.
- **The file holds only what the vault set,** plus `"config-version"`, the schema version it was written for. The value in effect is the schema's defaults with the file's values merged over them: objects key by key, while a list the vault set replaces the default list whole. A vault that changed nothing has no file; an update can improve a default without touching the vault's file.
- **Schema subset:** `type`, `properties`, `required`, `items`, `enum`, `default`, `description`, `minimum`, `maximum`, `additionalProperties`; at the root also `title`, `config-version` and `migrations` (steps that `rename` or `remove` settings, each with the `to` version it reaches). `core/scripts/config.py` checks them with the Python standard library alone.
- **Who writes them:** only `Operation: config`, or the user by hand. A module's own operations read their module's file; nothing else in the vault reads `_2b/config/`. `init-vault` and `add-use-case` create nothing (defaults need no file); the first change creates the folder and the file. `remove-use-case` leaves the module's file in place, like its pages. `update-vault` never edits these files: when a schema's `config-version` goes up, its migration note says what changes and `health` offers `config.py migrate`.
- **Without Python,** the agent may edit a file by hand with the same before-and-after read-back and yes, writing only values the schema allows; the next `health` run validates it. The user may also edit a file by hand; `health` reports anything invalid.

The script is run in place, with the Python command `_2b/health.json` records for this machine (see `core/ops/tooling.md`, Framework scripts):

```
python -E -P _2b/framework/core/scripts/config.py show <name> --vault <vault root>
python -E -P _2b/framework/core/scripts/config.py set <name> <setting path> <value> --vault <vault root> --dry-run
python -E -P _2b/framework/core/scripts/config.py set <name> <setting path> <value> --vault <vault root>
python -E -P _2b/framework/core/scripts/config.py unset <name> <setting path> --vault <vault root>
```

A setting path is dotted, with list positions as numbers (`series.0.name`); a value is read as JSON when it parses (`14`, `true`, `["a", "b"]`) and as plain text otherwise. `set` and `unset` refuse a value the schema doesn't allow and say why; `--dry-run` returns the before and after without writing.

## Operation: config \<optional: key or settings name\> \<optional: setting path\> \<optional: new value\>

Reviews or updates the vault's `## Vault config` section (see Vault config above) and its central settings in `_2b/config/` (see Central settings above). Available in every vault; if the section doesn't exist yet, the first value set creates it.

**Central settings forms.** When the first argument names a module that declares `config` or a shared settings file, rather than a `## Vault config` key:

- **`config <name>`:** every setting with its value in effect, whether the vault set it or it's the default, and its description (`config.py show`). Report any validation errors after the table.
- **`config <name> <setting path> <value>`:** run `set` with `--dry-run`, show the before and after, and on the user's yes run it without `--dry-run`. To return a setting to its default, `unset` the same way.
- **Changes asked for in plain words** ("add my weekly 1:1 with Sam as a series", "move morning prep to 8:30"): work out the setting paths and values, show the whole change as before and after, and apply each `set` or `unset` on one yes.
- **Every write** appends one line to `Wiki/Log.md`: `- <date> — config: <name> <setting path> <old value> → <new value>` and the reason, if given. A long value (a whole list item) is summarized in a few words.

The steps below are for `## Vault config` keys.

1. **No arguments:** display every current setting, the value in effect, and where it came from: for `citation-rigor`, which active module(s) it was resolved from (e.g. "standard — max of Competitive Intelligence (standard) and Product Discovery/Decision-Making (standard)"), shown only if a Research-requiring flavor is active; for `git-check-interval`, the value or "1 day (default)", plus whether the vault has a git remote for it to apply to; for `output-folder`, the name or "Outputs (default)"; for `digest-topics`, the topics or "not set".
2. **`<key> <value>`:** validate the value against that key's allowed set (a module setup key must be one of its question's `options`, or free text if it has none; `citation-rigor` must be `strict`/`standard`/`light`; `git-check-interval` is a number of hours or days, e.g. `6 hours` or `2 days`, or `off`; `digest-topics` is free text, or `none` to remove it). `output-folder` can't be set: say it was fixed at `init-vault` and why (see Vault config above). If the requested `citation-rigor` value is *looser* than what the active flavors would currently resolve to, warn plainly that this lets a stricter flavor's claims go under-enforced — but still apply it once the user confirms; never silently block a deliberate override.
   - **Changing a module setup answer:** say what it means first: folders or pages the new answer adds (created on the user's yes), and existing pages written under the old answer (e.g. contact-page log entries when switching to an `Interactions/` folder). Offer to convert them one decision at a time, or leave them as they are; never move or rewrite content silently.
   - **Changing a recipe's options key** (e.g. `work-options`): show what each newly ticked option turns on and run `add-use-case` for the modules it needs; an unticked option disables nothing and removes nothing, it only stops the steps that read it (say so).
   - **Changing `command-adapters` or `command-adapter-agents`:** show `adapters.py plan` for the new value (files to add or remove), and on yes run `adapters.py write` after updating the section.
3. Update `## Vault config` with the new value and append the change (old value, new value, reason if given) to `Wiki/Log.md`.
4. `Operation: add-use-case` calls into this same logic when a newly activated flavor would change the resolved value — proposing the recomputed tier as a normal confirm-before-apply step, the same as any other change that operation makes, rather than a separate silent recalculation. If the current value was a manual override (not what the active flavors would compute), say so explicitly and ask whether to keep the override or recompute.
