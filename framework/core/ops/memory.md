---
name: memory
kind: core-op
load-before: Operation: memory; saving, updating or deleting a memory; lint and review memory checks
---

# Vault memory and Operation: memory

What this vault has learned about how its user wants things done, kept in the vault so every agent tool and every computer sees it. The rules for when to save are in the kernel (Vault memory). This file has the format and upkeep.

## Format

One memory per file in `_2b/memory/`, named `<short-kebab-slug>.md`:

```markdown
---
type: memory
kind: preference | correction | fact | procedure | source
applies-to: core | <module slug> | <operation name>
created: 2026-12-10
last-confirmed: 2026-12-10
origin: user asked to remember | correction | confirmed approach | observed
---

<The memory itself, one fact, in a sentence or two.>

**Why:** <what prompted it, so it can be judged later instead of followed blindly>
**How to apply:** <when it applies and what to do>
```

- **Kinds:** `preference` (how the user wants something done), `correction` (something the agent got wrong and how to do it instead), `fact` (about this vault: a tool it uses, a naming habit, where something lives), `procedure` (steps that worked for a recurring task), `source` (a source this vault's searches should always check). **Why** and **How to apply** are required for `preference` and `correction`, optional for the rest.
- **`applies-to`** decides when the memory is loaded alongside a module or operation file (kernel, "Load before acting" step 4). `core` applies everywhere. Several values may be listed.
- **Index:** one line per memory under `## Vault memory` in `2b-instructions.md`: `- [<title>](_2b/memory/<slug>.md) — <applies-to>: <one-line hook>`. Keep each line short; the index is read every session. No frontmatter or memory content in the index itself.
- Memory files use no `#type` or `#status` tags and no `- [ ]` checklist lines, so plugins that index `_2b/` (Dataview, Bases, Tasks) don't pick them up in vault queries.

## Saving and changing

- Before writing, check the index for a memory that already covers it, and update that file (and its index line) instead of adding a second one. Set `last-confirmed` to today whenever the user confirms a memory still holds.
- Convert relative dates to absolute ones. Name pages and fields exactly as they appear in the vault.
- A memory may set defaults and fill gaps; it never loosens a boundary. If the user asks for something that would, say it would have to be a rule change and that boundaries can't be loosened locally.
- Tell the user in one line what was saved, updated or deleted.
- Append saves, updates and deletions to `Wiki/Log.md` (title and kind only).

## Operation: memory \<list | show \<memory\> | forget \<memory\>\>

`_2b/` is excluded from Obsidian search, so this is the quick way to review memory.

- **`list`** (default): the index, grouped by `applies-to`, with `last-confirmed` dates.
- **`show <memory>`:** the full file.
- **`forget <memory>`:** show it, confirm, then delete the file and its index line, and log it.
- The user can also ask in plain words ("what do you remember about ingest?", "forget the sponsor rule").

## Upkeep

- **`lint`** checks: every index line points to an existing file and every file has an index line; two memories saying the same thing; two memories that contradict each other; a memory naming a page, field, folder or operation that no longer exists; a memory that contradicts current framework text or an extension. Report these; fix only the mechanical ones (a missing index line) without asking.
- **`review`** lists memories whose `last-confirmed` is more than 180 days old and asks whether each still holds.
- **`update-vault`** checks memories whose `applies-to` names a module or operation that changed in the update, shows each one next to the change, and asks whether to keep, rewrite or forget it. It also offers to write up memories that would help any vault as a proposal for the framework, with vault-specific names removed.
- **Publishing:** Vault Publishing never exports `_2b/`.
