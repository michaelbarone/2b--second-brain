---
name: config
kind: core-op
load-before: Operation: config; any change to ## Vault config; resolving citation-rigor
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
- <module setup key>: <answer>   (one per enabled module's setup question)
```

**Module setup answers** (`crm-log`, `research-sources`, …) are defined by each module's `setup` frontmatter (see `core/lifecycle/instructions-file.md`, Module setup questions). The module's text reads its answer from here; a missing key means the question's default.

`init-vault` writes this section for the first time, computed from the enabled modules. `citation-rigor` is present only if a Research-requiring flavor was selected. `git-check-interval` is written only when the user sets it; a missing key means the default, `1 day` (see `core/ops/remote-sync-check.md`). `output-folder` is written only when the user renames `Outputs/` in the Interview; a missing key means `Outputs`. `digest-topics` is written only if the user wants `Operation: digest`. A vault with none of these has no section until `Operation: config` first sets a value, which creates it. `Operation: config` (below) is the only supported way to review or change it afterward (`output-folder` can be reviewed but not changed) — never hand-edit this section directly, so `Wiki/Log.md` always has a record of who changed what and why. Future vault-level settings beyond citation-rigor belong in this same section as new lines, not a second config mechanism.

**`output-folder`** is set once, by `init-vault`, and never changed afterward: renaming the folder later would mean moving files and fixing every saved path that names it (restore indexes in `Archived/`, Vault Publishing's config entries, custom graph color groups). Framework files always say `Outputs/`; they're never rewritten with the vault's name. In a vault with an `output-folder`, read every framework mention of the output layer as that folder, and whenever an operation writes a path, page name or text into the vault:
- Replace the folder name `Outputs/`, including inside longer paths (`Outputs/Product Discovery/` becomes `Findings/Product Discovery/`), and the capitalized word `Outputs` where it names the layer (an Outputs page, this flavor's Outputs path, `draft <Outputs page>`).
- Fix the grammar around it: "an Outputs page" becomes "a Findings page".
- Never replace it inside a standard file's content, inside `_2b/framework/`, inside version lines or changelog text, or in the lowercase words output, outputs or findings. The standard graph colors already match `Outputs/`, `Findings/`, `Playbooks/`, `Deliverables/` and `Recommendations/`. A name outside those gets no color from the standard file; `init-vault` may offer the user a custom color group for it, kept ahead of the standard groups (see `core/ops/standard-files.md`).

## Operation: config \<optional: key\> \<optional: new value\>

Reviews or updates the vault's `## Vault config` section (see Vault config above). Available in every vault; if the section doesn't exist yet, the first value set creates it.

1. **No arguments:** display every current setting, the value in effect, and where it came from: for `citation-rigor`, which active module(s) it was resolved from (e.g. "standard — max of Competitive Intelligence (standard) and Product Discovery/Decision-Making (standard)"), shown only if a Research-requiring flavor is active; for `git-check-interval`, the value or "1 day (default)", plus whether the vault has a git remote for it to apply to; for `output-folder`, the name or "Outputs (default)"; for `digest-topics`, the topics or "not set".
2. **`<key> <value>`:** validate the value against that key's allowed set (a module setup key must be one of its question's `options`, or free text if it has none; `citation-rigor` must be `strict`/`standard`/`light`; `git-check-interval` is a number of hours or days, e.g. `6 hours` or `2 days`, or `off`; `digest-topics` is free text, or `none` to remove it). `output-folder` can't be set: say it was fixed at `init-vault` and why (see Vault config above). If the requested `citation-rigor` value is *looser* than what the active flavors would currently resolve to, warn plainly that this lets a stricter flavor's claims go under-enforced — but still apply it once the user confirms; never silently block a deliberate override.
   - **Changing a module setup answer:** say what it means first: folders or pages the new answer adds (created on the user's yes), and existing pages written under the old answer (e.g. contact-page log entries when switching to an `Interactions/` folder). Offer to convert them one decision at a time, or leave them as they are; never move or rewrite content silently.
3. Update `## Vault config` with the new value and append the change (old value, new value, reason if given) to `Wiki/Log.md`.
4. `Operation: add-use-case` calls into this same logic when a newly activated flavor would change the resolved value — proposing the recomputed tier as a normal confirm-before-apply step, the same as any other change that operation makes, rather than a separate silent recalculation. If the current value was a manual override (not what the active flavors would compute), say so explicitly and ask whether to keep the override or recompute.
