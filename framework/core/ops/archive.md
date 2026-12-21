---
name: archive
kind: core-op
load-before: Operation: archive, restore, delete; anything under Archived/
commands:
  - {"name": "archive", "args": "<topic | page>", "description": "Move a finished topic or page out of the vault's active content into Archived"}
  - {"name": "restore", "args": "<archive>", "description": "Bring an archived topic back into the vault"}
  - {"name": "delete", "args": "<archive> [files]", "description": "Permanently delete archived content, with its own confirmation"}
---

# Operation: archive, restore and delete

## Operation: archive \<topic | page\>

Clears a finished topic out of the live vault, to cut clutter and keep old research out of the agent's context. Every page created for the topic moves into `Archived/<slug>-<YYYY-MM-DD>/` (see the kernel's Core vault map). Nothing is deleted: `Operation: restore` brings the topic back, and `Operation: delete` removes it for good. A single page works the same way, as a topic of one. `<slug>` is the topic name in kebab-case.

1. **Find the members.** A page belongs to the topic if it was created for it. Propose members from links first, `created` dates second, and `Wiki/Log.md` as a last resort. System and common pages are never members, even though they link to the topic: `Wiki/Index.md`, `Wiki/Log.md`, board files, `Projects/Directory.md`, `Bibliography.md`, `Dashboard.md`, `Ecosystem.md`, anything in `_2b/`, and any page other topics use. A page created for this topic but since linked from a live page outside it is shared and stays. Only links from live pages count, so once every topic using a shared page has been archived, the last archive includes it. An active module's `**Archive behavior:**` line may exclude pages or add rules.
2. **Preview, then confirm.** Show:
   - the members, grouped by folder, with `Raw/` files called out
   - the shared pages that stay, and how many links on each will be marked
   - the `Wiki/Index.md` lines, board cards and `Bibliography.md` entries to be removed
   - warnings about open work, such as an open contradiction, a board card in progress, or a module's own open items. These are for context: the user decides whether to go ahead.
   - how to undo it (`Operation: restore`)

   Nothing moves until the user confirms. The user may add or drop members before confirming.
3. **Move the members** into `Archived/<slug>-<date>/`, each keeping its original folder path inside it (e.g. `Archived/<slug>-<date>/Wiki/Concepts/<page>.md`). Files are moved, never edited. `Raw/` files move unchanged.
4. **Mark links on retained pages:** each link to a member becomes `[[Page]] *(archived)*`. Append-only pages (`Wiki/Log.md`, and any a module declares) are left as they are.
5. **Remove live references:** the members' `Wiki/Index.md` lines, the topic's board card lines, and its `Bibliography.md` entries. A card's task page moves with the other members; the card itself is a line of text in the board file, so it's cut from there.
6. **Write the restore index**, `Archived/<slug>-<date>/Archive Index - <slug>-<date>.md`: the reason for archiving, each member's original path, the removed Index lines, Bibliography entries and board cards (text and column), and the pages that got `*(archived)*` markers.
7. Append to `Wiki/Log.md`: the topic, date, reason, and number of pages. Once the archive is deleted, this is the only trace left.

## Operation: restore \<archive\>

Also `Operation: unarchive`. Reverses `Operation: archive` for one archive folder.

1. **Preview, then confirm:** what moves back, which markers are removed, and which Index lines, board cards and Bibliography entries return. If a live page now has the same name as an archived one, stop and ask how to resolve it (rename one of them, or leave that file archived).
2. Move each file back to its original path. Remove the `*(archived)*` markers. Put back the Index lines, Bibliography entries and board cards (in their recorded columns) from the restore index. Remove the emptied archive folder and its restore index.
3. **Re-link automatically:** re-run `Operation: ingest`'s linking steps (4–6) for the restored pages against the current wiki, including the contradiction check. This adds the links that pages created since the archive would have gotten, and flags newer sources that conflict with the restored claims.
4. Append to `Wiki/Log.md`.

## Operation: delete \<archive\> [files]

Permanently removes an archive, or only the named files inside it. Works only inside `Archived/`: nothing in the live vault is deleted by this operation. Runs only when the user asks for it, never offered as part of `archive`.

1. **Preview:** every file to be removed; every marked link that will be converted; and every claim on a live page whose only citation is a file being deleted. State plainly that without version control (e.g. git) or a sync service's file history, deleted files can't be recovered.
2. **Explicit confirmation**, separate from any earlier archive confirmation.
3. **Claims left without a source:** the user decides each one (keep, remove, or reword). Anything left undecided is marked `unverified (deleted YYYY-MM-DD)`.
4. Delete the files. Convert each marked link to plain text: `Page (deleted YYYY-MM-DD)`. Deleting a whole archive removes its folder and restore index; deleting only some files updates the restore index.
5. Append to `Wiki/Log.md`.
