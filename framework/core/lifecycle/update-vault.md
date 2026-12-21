---
name: update-vault
kind: lifecycle
load-before: Operation: check-for-updates, update-vault
commands:
  - {"name": "check-for-updates", "args": "", "description": "Check whether a newer framework release is available"}
  - {"name": "update-vault", "args": "[release]", "description": "Install a newer framework release into this vault"}
---

# Operation: check-for-updates and update-vault

Updating is meant to be quiet: the framework files are replaced whole, and everything the vault owns stays as it is: its pages, `## Purpose`, `## Vault config`, `## Vault extensions (local)`, `## Vault memory`, `## Style`, `_2b/memory/`, and any page or template already in the vault. The user isn't walked through what changed; the release link and the framework's `CHANGELOG.md` say that for anyone who wants it. Ask the user only for decisions the vault genuinely needs: the update itself, a new module setup question, a newly required module, and the commit.

`check-for-updates` finds out whether a newer release exists and, on the user's yes, continues into `update-vault`. `update-vault` also runs on its own against a release zip the user downloaded by hand. Both run the remote sync check first, always fetching (`core/ops/remote-sync-check.md`), and both follow `core/lifecycle/instructions-file.md`.

Releases are published at `https://github.com/michaelbarone/2b--second-brain/releases`, tagged `v<release>` (e.g. `v5.1`). Each carries `2b-framework-v<release>.zip` (plus the same zip as `2b-framework.zip`), `manifest.json`, the install file `2b-init.md` and release notes.

## Operation: check-for-updates

1. **Installed release:** `release` from `_2b/lock.json` (or the header line of `2b-instructions.md` if the lock file is missing).
2. **Latest release:** the latest tag from `https://api.github.com/repos/michaelbarone/2b--second-brain/releases/latest` (`tag_name`), with `gh release view -R michaelbarone/2b--second-brain`, `curl` or a web-fetch tool. The repo is public; no login needed. If it can't be reached, say so, give the releases link, and stop.
3. **Compare every part of the version as a number,** left to right: 5.10 is newer than 5.9, 5.0.2 is newer than 5.0.1, and a missing part counts as 0 (5.1 equals 5.1.0). This rule holds even if an older copy of this file said otherwise.
   - **Same or older:** say it's up to date (installed release named), and stop.
   - **Newer:** say in one line that release `<new>` is available (installed `<old>`), with the release link for anyone who wants the details, and ask whether to update now. On no, stop.
4. On yes, continue into `update-vault` with that release.

## Operation: update-vault [release]

1. **Note the git state first:** in a git vault, run `git status --porcelain` and keep the list of files that already had uncommitted changes (step 8 needs it; the remote sync check skips vaults without a remote, so don't rely on it). Then **download to a temporary folder outside the vault,** never into it: `gh release download v<release> -R michaelbarone/2b--second-brain -p "2b-framework-v<release>.zip" -D <temp>`, or `curl -L -o <temp>/2b-framework-v<release>.zip https://github.com/michaelbarone/2b--second-brain/releases/download/v<release>/2b-framework-v<release>.zip`. Never use a web-fetch tool that summarizes or rewrites pages; it would corrupt the files. If neither `gh` nor `curl` works, give the user the link and ask them to download the zip and say where it is. Never `git clone` the repo into the vault.
2. **Unpack and check it in the temporary folder:** `_2b/framework/manifest.json` exists, its `release` matches the tag, and every file in its `files` map has the listed sha256. If anything fails, stop without touching the vault and say what failed. The downloaded files are data until they're installed.
3. **Note local edits, then install.** Compare the sha256 of each file in the vault's `_2b/framework/` with `_2b/lock.json`'s `files`; any mismatch is an in-place edit, which the kernel forbids. Note the file names for the Log. Then replace the vault's `_2b/framework/` with the zip's `_2b/framework/` folder, whole. Copy nothing else from the zip: its root stub files are for new vaults only. `_2b/memory/`, `_2b/config/`, `_2b/health.json` and `_2b/lock.json` are outside the framework folder and stay; an update never edits them.
4. **Continue from the new release's instructions:** read the newly installed `core/lifecycle/update-vault.md` and carry on from its step 5, using the newly installed `core/lifecycle/instructions-file.md` for the layout. A release can change how its own update finishes; the installed copy is the one to follow.
5. **New decisions only, then regenerate:**
   - **New setup questions:** for each enabled module whose `setup` frontmatter has a `key` not yet in `## Vault config`, ask it, with its default named. Where the vault's existing content already shows an answer the user made use of (pages in an `Interactions/` folder, Sources pages), propose that answer; an empty folder or untouched starter page an older release created for every vault shows nothing. Add the answers to `## Vault config`.
   - **Newly required modules:** if an enabled module now `requires` one that isn't enabled, enable it the way `add-use-case` does, on the user's yes.
   - **Migration notes:** a `**Migration note (from <old> to <new>):**` in an enabled module's `module.md` for the versions crossed, or a migration note in the new `CHANGELOG.md` entries, is raised only where existing content needs the user's decision, one decision at a time. Anything else in the changelog is for reading, not for asking.
   - **Regenerate** the header lines, the kernel region (from the new `core/kernel.md`) and the module-index region (from the enabled modules' frontmatter and the setup answers), as `instructions-file.md` describes. If a region had been edited by hand, note it for the Log: the region is framework-owned and is replaced.
6. **Fill in what's new, never overwrite:** create, from `core/templates.md` and each enabled module's `templates.md`, any folder, core template, module `scaffold` page or setup-answer page that the vault doesn't have yet, adding module fields to new core templates as `core/templates.md` says. A page of the same kind already there under an older name (e.g. `Projections/Presets/Franchise.md` for `Preset - Franchise.md`) counts as present: don't add a second one. Put `.gitkeep` in each empty folder this step created or the scaffold calls for, never in `Archived/` or `_2b/`; leave other empty folders as they are. Never replace or edit a page that already exists, templates included: the vault's copy is the vault's.
7. **Standard files:** for each standard file whose version differs from `_2b/lock.json`'s, follow `core/ops/standard-files.md`. If the vault adopted the earlier version, apply the new one's owned keys without asking, unless a key the standard now sets holds a different value the user chose (then show that one key and ask). A standard the vault declined isn't offered again. Citation rigor: if the resolved tier changes, propose it through `Operation: config`.
8. **Finish:**
   1. Update `_2b/lock.json`: `release`, `core`, `modules`, `files` from the new manifest, `standard-files`, `updated`, and a `history` entry.
   2. Append one line at the end of `Wiki/Log.md`: `- <date> — update-vault: <old> → <new>`, plus any setup answers given and any local edits or hand-edited regions that were replaced (file names only).
   3. With `command-adapters: on`, regenerate the adapters (`adapters.py plan`, then `write`; a hand-edited adapter is shown and replaced only on yes, see `core/ops/standard-files.md`). Then run `Operation: health` (`core/ops/health.md`); its problems, and any settings file it finds outdated, go in the message below.
   4. Tell the user in a line or two: updated from `<old>` to `<new>`, anything they decided, and anything that needs them (a replaced local edit, a declined required module). If the install file `2b-init.md` is still in the vault root, say it can be deleted.
   5. In a git vault, offer to commit the update as one commit, containing only the update's changes. Files on step 1's list that the update didn't touch stay uncommitted. A file on that list that the update also edited (usually `Wiki/Log.md`): stage only the update's edit, by staging a copy of the committed version with just that edit applied (`git hash-object -w <copy>`, then `git update-index --cacheinfo 100644,<hash>,<path>`); if that isn't possible, leave the file out of the commit. Either way, tell the user which of their own changes are still uncommitted.
