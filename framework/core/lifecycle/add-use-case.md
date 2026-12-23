---
name: add-use-case
kind: lifecycle
load-before: Operation: add-use-case, remove-use-case
commands:
  - {"name": "add-use-case", "args": "", "description": "Enable a module (use case) in this vault"}
  - {"name": "remove-use-case", "args": "<module>", "description": "Disable a module in this vault, keeping its pages"}
---

# Operation: add-use-case and remove-use-case

Every module is already installed in `_2b/framework/modules/`. Enabling one adds its entry to the module index and scaffolds its folders; disabling one removes the entry and leaves its content alone. Both follow `core/lifecycle/instructions-file.md`, and both run the remote sync check first (`core/ops/remote-sync-check.md`).

## Operation: add-use-case

Run any time.

1. Read `_2b/lock.json` for the enabled modules; list the modules in `core/catalog.md` that aren't enabled. An enabled slug that an installed module names in `replaces` counts as that module: the vault's update didn't finish, so finish it as `update-vault` step 5 describes before going on.
2. **Recipe check first:** if an enabled module is a core member of a recipe whose other core members aren't enabled, suggest them (e.g. a vault with Due Diligence but not Meeting Library). A suggestion only. A vault with a recipe's options key (e.g. `work-options`) is offered its unticked options first; ticking one updates the key.
3. Walk the user through the catalog entries for the modules not yet enabled, in plain language, as `init-vault`'s Interview does (including the base and flavor, citation-rigor and shared-storage explanations), and ask which to add. None is a fine answer: stop cleanly.
4. **Required bases:** add every module a picked module `requires`, transitively (adding Due Diligence to a vault with neither base adds Research and Projections). Confirm with the user, naming what each base does; never add one silently.
5. **Setup questions:** ask each picked module's `setup` questions, as `init-vault`'s Interview step 6 does, and add the answers to `## Vault config` (create the section if needed).
6. For each module to enable, read its `module.md`, then:
   - add its entry to the module-index region of `2b-instructions.md` (bases first), and its slug to the header line;
   - scaffold as `init-vault`'s Scaffold step 4 does: its folders, folders and pages its setup answers add, and its `scaffold` pages from `templates.md`, writing `Outputs/` paths with the vault's `output-folder`, with `.gitkeep` in any folder left empty; and add any fields it lists for core templates, or for a required module's templates, to the vault's existing `_Template.md` files (adding lines only, never changing the user's own edits);
   - check for collisions: a path or page name another enabled module or an existing page already uses is flagged, never merged or overwritten.
7. **Citation rigor:** if a new module declares a tier, recompute the strictest across all enabled modules. If the vault's value would change, propose it through `Operation: config`'s confirm step; create `## Vault config` if it doesn't exist yet.
8. **Extensions and memory:** never edit them. Flag any extension line or memory that conflicts with a newly enabled module.
9. Update `_2b/lock.json` (`enabled`, `modules` with each new module's version, a `history` entry).
10. Re-run `init-vault`'s plugins-and-tooling step for the new modules' recommendations.
11. With `command-adapters: on`, regenerate the adapters (`adapters.py write`, `core/ops/standard-files.md`), then run `Operation: health` for the newly enabled modules (`core/ops/health.md`).
12. Report what was enabled, what was scaffolded and where, and any health problems, and append to `Wiki/Log.md`.

## Operation: remove-use-case \<module\>

Stops a module from being loaded. Its pages, folders and data stay where they are.

1. **Check dependents:** if another enabled module `requires` it, say which, and stop unless the user removes that one too.
2. **Preview:** the index entry and header slug to be removed; that its folders, pages and settings file (`_2b/config/<slug>.json`, if any) stay and will no longer follow the module's rules or be checked by its lint steps; extension lines and memories tagged for it (offer to keep, delete or leave them); whether removing it lowers the vault's resolved `citation-rigor` (shown as a proposal through `Operation: config`, never applied silently). Confirm before changing anything.
3. Remove the entry from the module-index region and the slug from the header line. Update `_2b/lock.json`. With `command-adapters: on`, regenerate the adapters, which removes the module's (`adapters.py write`).
4. Suggest `Operation: archive` if the user also wants the module's content out of the way.
5. Report and append to `Wiki/Log.md`.

Enabling the module again later restores its index entry; its existing pages are picked up as they are.
