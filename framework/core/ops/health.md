---
name: health
kind: core-op
load-before: Operation: health; the end of init-vault, update-vault and add-use-case; an operation finding a declared need missing
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": false, "without": "framework scripts don't run: central settings are edited by hand and checked at the next health run, and script-only steps are skipped"}
  - {"kind": "package", "name": "youtube-transcript-api", "required": false, "without": "video transcripts come from the browser or paste fallbacks (see core/ops/tooling.md)"}
commands:
  - {"name": "health", "args": "[module | all] [fix]", "description": "Check runtimes, packages, connectors, settings and scheduling on this machine, and offer repairs"}
---

# Operation: health \[module | all\] \[fix\]

Checks that what this vault's framework and enabled modules need is present and working on this machine: runtimes, packages, connectors and settings. It reports problems first, records the result in `_2b/health.json`, and offers repairs, each run only on the user's yes.

**When it runs:** at the end of `init-vault`, `update-vault` and `add-use-case` (for the modules just enabled); when the user asks; and when an operation finds that something a module declares in `needs` is missing. Not at session start: the kernel's framework check already runs there, and a health run calls connectors. With a module slug it checks that module and core; with `all` or no argument, core and every enabled module.

## What modules declare

A module's `needs` frontmatter lists what it uses, one JSON object per line (core's own are in this file's frontmatter):

```
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": true, "without": "what the module can't do without it"}
  - {"kind": "package", "name": "<pip package>", "required": false, "without": "..."}
  - {"kind": "connector", "name": "calendar", "required": true, "without": "..."}
```

- `kind`: `runtime` (`python`, `node`), `package` (a Python package, installed only on the user's yes and never into the vault) or `connector` (a kind of tool the agent reaches, such as calendar, chat, documents, tracker or meeting transcripts).
- `required`: whether the module's main work stops without it. `without`: what is lost, in plain words; the report quotes it.
- `min` (optional): the lowest version that works.
- A module can add its own checks with a `health` hook (`hooks: {health: <file>}`), run as check 6.

## Checks, in order

Each result gets one of five labels: **ok**, **missing** (a required need is absent), **degraded** (an optional need is absent, or a required one works only partly), **failed** (present but erroring), **not checked** (skipped, with the reason). Connectors are sources, so check 4 uses the source-status labels instead: **returned**, **checked and empty**, **permission denied**, **errored**, **not connected**. An empty schedule `timezone` while the user's own contact page has one is reported, with the offer to set it (`Operation: config schedule`), since scheduled jobs would follow this computer's zone while modules follow the page. A required connector that is **not connected**, **permission denied** or **errored** counts as a problem, quoting its `without`, unless no source is registered for it yet and the module has a setup operation that registers one (Professional Base's `work-setup` registers the calendar): then it's reported as **not set up yet**, naming that operation, and not counted (health right after `init-vault` runs before that setup); an optional one is reported but not counted (a registered file standing in for a connector, `connector: file`, counts as connected when the file can be read).

1. **Framework:** `_2b/framework/manifest.json` names the release in the header of `2b-instructions.md`, and each file's sha256 matches `_2b/lock.json` (the session-start check, reused). A mismatch offers the repair step in `core/lifecycle/init-vault.md`.
2. **Runtimes:** find the Python command that works on this machine: try `python`, then `py -3` on Windows, then `python3`, running `python -E -P _2b/framework/core/scripts/vault.py info --vault <vault root>` with each until one prints `"python-ok": true` (Python 3.11 or later). Keep that command for the rest of the run and record it. `node --version` only where a module declares Node.
3. **Packages:** each declared package, with `<python command> -m pip show <package>` (or the import check `core/ops/tooling.md` gives for it), and its version.
4. **Connectors:** for each declared connector, look for a matching tool among the agent's own tools and make one minimal, read-only call (list one calendar event, read one channel's name, fetch one page title). Scripts can't see the agent's tools, so this check is always the agent's. Never write, send or post anything to check a connector. A need met by a registered `connector: file` source (`core/ops/sources.md`) is checked by reading the file instead: **ok** if it exists and parses, **degraded** if it's more than a day old, **missing** if it's gone.
5. **Settings:** `<python command> -E -P _2b/framework/core/scripts/config.py validate all --vault <vault root>`. Report each file as `ok`, `invalid` (with the errors), `outdated` (its `config-version` is older than the schema's; offer `migrate`) or `unclaimed` (no enabled module or core feature has a schema for it; it stays until the user deletes it). If the vault has a source registry, also run `sources.py check --vault <vault root>` and report its problems (sets naming unknown or retired sources, labels naming unknown contexts, duplicate IDs). Without Python, report settings as **not checked**.
6. **Module checks:** each enabled module's `health` hook, in module-index order.
7. **Scheduling:** `<python command> -E -P _2b/framework/core/scripts/schedule.py check --vault <vault root>`. It reports invalid settings or job pages, a clock that hasn't ticked within twice its interval, an empty agent command, overdue entries, a stuck run lock and the number of pending items. Report each problem as **degraded**. When the result has a `reminder` (scheduled work exists but no clock calls it), show the reminder in full: the exact command, the scheduler example and the interval (`core/ops/schedule.md`). With no scheduled jobs or triggers, report **ok** (not used). Without Python, **not checked**.
8. **Command adapters** (with `command-adapters: on`): `<python command> -E -P _2b/framework/core/scripts/adapters.py check --vault <vault root>`. Missing, out-of-date or extra adapters are **degraded**, with `fix` regenerating them (`adapters.py write`). A hand-edited adapter, or a file of the user's own at an adapter path, is listed and left alone unless the user says otherwise. With `command-adapters` off or unset, **not checked**.

## Report

Follow the chat readability rule of any enabled module that has one; otherwise, plain headings.

- **Problems first:** each with its label, what it affects (the need's `without`), and the fix.
- **Then what passed,** one line per check.
- Say which Python command this machine uses, or that none was found and what that means (the core `without` above).

## Record

Write the result with `<python command> -E -P _2b/framework/core/scripts/vault.py record-health --vault <vault root>`, passing on stdin a JSON object: `python-command` (the working command, or null), `python-version`, `release`, and `checks`, a list of `{"check", "name", "label", "detail"}`. The script stores it in `_2b/health.json` under this machine's name, so each computer that shares the vault keeps its own result. Without Python, write the same shape by hand, under the machine's name.

`_2b/health.json` is committed with the vault. Any operation that runs a framework script reads this machine's `python-command` from it instead of probing again, and reruns check 2 only if that command fails.

## Repairs

With `fix`, or offered after the report. List each repair with what it does; run each only on the user's yes. Every repair is safe to run twice.

- **Framework mismatch:** the repair step in `core/lifecycle/init-vault.md`.
- **Outdated settings file:** `config.py migrate <name> --dry-run` to show the change, then without `--dry-run` on yes.
- **Invalid settings file:** show the errors and the fix; change it through `Operation: config`.
- **Missing package:** offer to install it as `core/ops/tooling.md` says (user's Python or a virtual environment in the home folder, never the vault), and add it to `Ecosystem.md`.
- **Missing connector:** say which tool to connect and what works without it; the agent can't connect one itself.
- Module repairs from their `health` hooks.

Append one line to `Wiki/Log.md`: `- <date> — health: <n> problem(s)` and the repairs run, if any.
