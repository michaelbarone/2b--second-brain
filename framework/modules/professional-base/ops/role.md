---
name: role
kind: module-op
module: professional-base
load-before: Operation: role
commands:
  - {"name": "role", "args": "[list | add <name> | change <role>]", "description": "List roles, add one, or change one's core responsibilities, extra criteria or references"}
---

# Operation: role

Part of Professional Base: read `modules/professional-base/module.md` first.

Role pages hold each role's core responsibilities grouped by how often, and, where it fits, extra criteria for senior or lead holders. They link the company's own documents for the position. A page is the only copy of its role's expectations, and its change log keeps every change with its reason. They are the user's context for running the team, not the company's official record: any official sign-off happens in the company's own systems. A page is open to whoever has access to the vault (`visibility: org` by default, or the work context the user names) and may be published, whole or in part, or included in 1:1 documents and feedback where it adds clarity.

## list (the default)

Run `roles.py list`. Show each role with its page, references, responsibilities by group, extra criteria levels, last change and the active people holding it, then any problems (`roles.py check`). Ask what to do next: add a role, change one, or nothing.

## add <name>

1. **Start from an example or blank:** `roles.py examples` lists the example roles (`modules/professional-base/roles-examples.md`). Offer the closest one; none applies until the user picks it.
2. **Company documents first:** ask whether the company has a position description, ladder or expectations document for the role. Register each as a source (`core/ops/sources.md`) before linking it; it's read live and cited, never copied.
3. **Preview:** `roles.py add <id> --name <name> [--example <id>] [--description <text>] --dry-run`. Show the page. The page's `visibility` is `org` by default (open to whoever has access to the vault), or the work context the user names.
4. **Write on a yes** (the same command without `--dry-run`), then offer the changes the user wants through `change` (wording, more responsibilities, extra criteria, references).

## change <role>

1. **Read it:** `roles.py show <role>`.
2. **Agree the changes** with the user. Each one has a reason and, when it starts later, an effective date. Write each responsibility as an outcome, what it is and what done looks like, never as an activity count; about 5 to 10 per role. Groups: daily, weekly, ongoing, per event. Extra criteria go under a level heading (for example Senior or Lead) and say what more is expected at that level. They're context for coaching, never a grade, and the ladder or rubric stays the authority on level.
3. **Preview:** write the changes file (`roles.py` usage shows its shape) and run `roles.py change <role> --file <changes> --dry-run`. Show the page, the change log lines and anything refused (a change with no reason, an item that isn't on the page, a reference that isn't a registered source). Refused changes are never guessed at.
4. **Write on a yes.** The result lists the people holding the role and a "Role change" topic line for each change. Meeting Cadence's prep adds those lines to each holder's next 1:1 (`modules/professional-base/hooks/role-changes.md`), so the change is discussed with them.
5. **Shared copy:** when the role page has a shared copy (`shared-url`) or the user wants one, write it with `shared_doc.py` as for any shared document, shown first and made on a yes.

Log one line in `Wiki/Log.md` (`role: <added or changed> <role>`), and report in the Chat output layout.
