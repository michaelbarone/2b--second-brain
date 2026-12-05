---
name: migrate
kind: lifecycle
load-before: moving a vault built from 2b-init.md 4.x (a 2b-instructions.md with a ## Generator versions section) to release 5.0 or later
---

# Migrate a 4.x vault

A 4.x vault has one large `2b-instructions.md` assembled from `2b-init.md`: framework text, the answers given at setup, and local edits, all mixed together. This moves it to the 5.x layout: the framework in `_2b/framework/`, a small `2b-instructions.md`, and the vault's own changes kept in extensions or memory. Run once per vault. It changes the instructions file, never the vault's content pages.

Run the remote sync check first, always fetching (`core/ops/remote-sync-check.md`). Strongly recommend committing (or otherwise backing up) the vault before starting; offer to commit on the user's yes. Read `core/lifecycle/instructions-file.md`.

## 1. Install the framework

If `_2b/framework/` isn't there yet, get the release as `update-vault` step 1 describes (temporary folder, `gh` or `curl`, checked against the manifest) and copy its `_2b/framework/` folder into the vault. The old `2b-instructions.md` is untouched so far.

## 2. Read the old file

1. From `## Generator versions`: the generator version the vault was last built or updated from, the active modules, and the standard-file decisions.
2. **Vault-owned parts:** the purpose, the tone (Style), digest topics, `## Vault config` (including `output-folder`), and `## Vault extensions (local)`.
3. **Everything else** is framework text as it was at that generator version, plus whatever this vault changed in it.

## 3. Find this vault's own changes

1. **Get the base:** the text of `2b-init.md` at the recorded generator version, from the release (`https://github.com/michaelbarone/2b--second-brain/releases/download/v<version>/2b-init.md`, downloaded to a temporary folder), or from the vault's own git history if it kept `2b-init.md`. Releases v4.31 and v4.35 don't exist; for those, use the nearest older release and expect more differences to review.
2. **Compare section by section:** each core section and each active module's block in the old `2b-instructions.md` against the same section of the base. Ignore what assembly itself changes: placeholders filled in, module folders added to the vault map, module tags and operations placed into core lists, the output folder's name written into paths.
3. **What's left is local.** List every remaining difference. For a vault with no base available, treat every difference from the new framework as possibly local and say so.

## 4. Decide each change with the user

Show each difference with where it sits, then ask, one at a time (group trivial wording differences together):

- **Extension:** a rule change that adds to or tightens a rule. It becomes a dated, tagged line in `## Vault extensions (local)` (`[module: <slug>]` or `[core: <operation>]`).
- **Memory:** a preference, correction, fact about this vault or procedure. It becomes a file in `_2b/memory/` with an index line, per `core/ops/memory.md`.
- **Already covered:** the 5.x framework now says the same thing or better. Drop it, saying where the framework covers it.
- **Drop:** no longer wanted.

A local change that loosened a framework boundary can't be kept as either: say so, and offer to raise it as a proposal for the framework instead.

## 5. Write the new layout

1. Write the new `2b-instructions.md` per `instructions-file.md`: header (the new release, the vault's modules), `## Purpose`, kernel and module-index regions, `## Vault config` (kept as it was, plus `digest-topics` if the vault had them, plus each enabled module's setup answers: infer each from the vault's existing content where it shows one, such as pages in `Interactions/`, confirm it with the user, and ask the rest as `init-vault`'s Interview step 6 does), `## Vault extensions (local)` (the old lines plus the new ones from step 4, each tagged), `## Vault memory` (index lines for the memories created), `## Style`.
2. Write `_2b/lock.json`: release, enabled modules and versions, files from the manifest, standard-file decisions carried over from `## Generator versions`, and a `history` entry noting the migration from the old generator version.
3. Create `_2b/memory/` (with `.gitkeep`) and the memory files.
4. Rewrite the agent stub files.
5. **Check nothing was lost:** every difference found in step 3 has a recorded decision; every old extension line is present or was explicitly dropped. Show the before and after sizes of `2b-instructions.md`.
6. Offer to delete the old `2b-init.md` from the vault root (it's in git history if the vault uses git) and to commit, each on the user's yes.

## 6. Then

Apply the standard files as `update-vault` step 7 does (notably `app.json`, which adds `_2b/` to Obsidian's excluded files), fill in missing templates and folders as its step 6 does, and append a summary to `Wiki/Log.md`: the old generator version, the new release, and counts of extensions, memories and dropped changes.
