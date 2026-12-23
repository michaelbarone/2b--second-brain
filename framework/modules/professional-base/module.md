---
name: professional-base
title: Professional Base
version: 1.2
kind: base
requires: [personal-crm-relationships]
folders: [Work/]
operations: [person-add, person-remove, person-review, role, work-setup]
load-before:
  paths: [Work/]
hooks:
  prep-meetings: hooks/role-changes.md
  health: module.md
  review: module.md
  publish: module.md
  archive: module.md
always:
  - "A shared document is written only through modules/professional-base/scripts/shared_doc.py, in the sections the meeting type owns; without Python the write is skipped and reported."
  - "Reports in chat follow the Chat output layout in modules/professional-base/module.md."
config: true
needs:
  - {"kind": "runtime", "name": "python", "min": "3.11", "required": true, "without": "people checks, working-hour checks and shared-document writes don't run; the agent reports them as skipped"}
  - {"kind": "package", "name": "tzdata", "required": false, "without": "on a computer with no system timezone database (usually Windows), working-hour checks use the computer's own timezone for everyone and say so"}
---

# Professional Base

**Module version: 1.2**

**Base module: never selected on its own; pulled in by the professional modules that require it. Requires Personal CRM / Relationships, where every person page lives.**

**Use case:** the shared people rules, shared-document interface, output guidance and chat layout the professional management modules use, so each of them states only what is its own. On its own it keeps person pages at work complete and consistent: who someone is across email, chat and tracker, their roles, hours and relationships, and when they joined or left.

- **Folders:** `Work/`, the working data of the professional modules, one subfolder per store, each added by the module that owns it (for example `Work/Meetings/`, `Work/Tracker/`, `Work/People/`; this module's own are `Work/Roles/` and `Work/Setup.md`). The pending queue and triggers live in core's `Routines/`, not here. `Work/` is outside the Wiki layers: it isn't indexed, linted as Wiki pages or archived by topic, and Vault Publishing never exports it.
- **Settings:** `_2b/config/professional-base.json` (schema `modules/professional-base/config.schema.json`), shown and changed through `Operation: config professional-base`:
  - `organization`: internal email domains, the organization's timezone and working hours, holidays (dates, or a registered source such as a holiday calendar), the user's own timezone. Values may instead be read from a registered company reference, cited.
  - `roles`: the roles people hold. Each has focus areas, checks (each `private` by default, or `shared`), extra sources, working hours and timezone, `references` (registered sources for the company's position, ladder or expectations documents; an older single `reference` still reads), its role `page` (default `Work/Roles/<role name>.md`) and an optional `shared-url` for a shared copy of the page. A person may hold several roles; their own fields add to or override a role's. The responsibilities themselves live on the role page, not in settings (see Roles).
  - `output`: output style (`bullets`, `narrative`, `action-items`, `terse`) and how many emojis (`full`, `status`, `off`), with overrides per meeting group. A single contact's override is an `output-style` field on their page.
  - **Example roles:** `modules/professional-base/roles-examples.md` holds six generic roles to start from, each with example core responsibilities (`roles.py examples`). Offer them when roles are first set up; none applies until the user picks it.
- **When enabled:** no setup questions. In a vault with `work-options` (the Work / Professional recipe), `Operation: work-setup` runs every module's first steps in one guided order. Otherwise offer once to fill the organization settings and the user's own page (`Operation: config professional-base`). Later is fine; until then working-hour checks use Monday to Friday, 09:00 to 17:00 in the user's timezone, and say so.

## People and identity

- **Person pages** are Personal CRM contact pages in `Contacts/`, with the fields this module adds (`modules/professional-base/templates.md`). Team pages stay in Team / Org Knowledge Base's `People/` when that module is enabled; role pages are this module's (see Roles).
- **Identity:** `ids` lists each identifier as `kind:value` (`email:`, `chat:`, `tracker:`, others as needed); email is the primary key. An identifier the agent inferred rather than read goes in `ids-unverified` until the user confirms it. An email address in one of `organization.internal-domains` is internal; any other is external.
- **Relationships** are two-way: `manager` and `reports`, `matrix`, `teams`, `projects`, `stakeholders`, with `previous-managers` and `previous-reports` kept. Setting one side proposes the other, written with `people.py link` on the user's yes.
- **Contact dates:** `last-<type>` fields (`last-1on1`, `last-feedback`) are written by `people.py touch`, never by hand, beside Personal CRM's `last-contact`.
- **Status:** `person-status` is `active` or `former`; `departed` is the date a person left and is never overwritten.
- **The user's own page** is a contact page with `self: true`. Modules that need it add their own sections.
- **Working time:** a person's timezone and hours come from their page, then their roles, then `organization` (for the user: own page, `organization.user-timezone`, this computer). A check such as "waiting over 2 working hours" counts only time inside that person's working hours, skipping holidays and their `time-off`. Times are shown in the user's timezone, with the other person's local time beside it when it differs ("10:00 PT (13:00 for them)"). Use `workhours.py`; without Python, say the count is approximate.
- **Visibility:** person pages are `visibility: private` unless the user labels one otherwise (`core/ops/visibility.md`).

## Roles

- **Role pages** (`Work/Roles/<role name>.md`, written by `roles.py` through `Operation: role`, template in `templates.md`): one page per role, the only copy of its expectations. Company references are linked and cited, never copied; **core responsibilities** are grouped daily, weekly, ongoing and per event, each with an ID (`C3`) so a record, note or change can tag it; **extra criteria for senior or lead holders** sit under a heading per level (`A2`) where they fit; a dated **change log** keeps each change's effective date and reason.
- **The user's context, not the official record:** changes are discussed in 1:1s (each returns a "Role change" topic line for every active holder's next 1:1, `hooks/role-changes.md`; none for ceremonies), and any official acknowledgement happens in the company's own systems. Pages are `visibility: org` by default; any write to a shared document is shown first and made on a yes.
- **Never a grade:** a role says what the job does; the ladder or rubric says how well. Nothing tracks whether items were done. A report's focus responsibilities live in Meeting Cadence's 1:1 record.

## Shared documents

One interface for documents shared with other people, such as a 1:1 document, for every professional module:

- **Read, then write by script.** The agent reads the document through its connector, saves the dump to a temporary file and passes it to `shared_doc.py`, which returns the single next write call with a revision check (Google Docs `writeControl.requiredRevisionId`, a Confluence version number, or a content hash for a local page). The agent makes that call, reads again and repeats until the script says `done`. The agent never works out positions or indexes itself.
- **Section ownership:** each meeting type names the sections the agent may write. The script refuses any other section, such as the other person's own topics.
- **What content can hold:** paragraphs, `- ` bullets, checkboxes (`- [ ] ` or `- [x] `), links written `[text](url)` (a heading in the same Google document is `#heading=<id>`), and markdown tables, the first row the header. Google Docs gets native checkboxes, linked text and real tables (each table follows the line before it); Confluence gets task lists, links and tables; a local page keeps the markdown.
- **What's there stays where it can:** in a Google document, when the new text only adds lines at the end of a section, or only removes lines, the call adds or deletes just those, because the API can't set a checkbox's ticked state and a rewrite would untick what people ticked. Otherwise the section is rewritten. Comparisons ignore checkbox markers and link targets, and read struck-through text as `~~text~~`.
- **Tick state:** the Google Docs read API doesn't say whether a checkbox is ticked. Scripts that need it take an export that shows it (the markdown export, where a ticked item reads `- [x] text`); a Confluence task list says it directly.
- **Agent guide:** a shared document can carry a short, versioned guide for the other person and their agent on how to use it. `shared_doc.py guide` says whether it's missing or out of date and returns the call that writes it.
- **Approval:** every write to a shared document is shown first and made only on the user's yes. A browser assistant may help where a connector can't do something, under the same rule.
- **Without Python** these writes are skipped and reported, never made by hand.

## Outputs about people

- **Company standards first:** a people output (feedback, review or promotion preparation, goals, a development plan) reads the registered company references for it first (ladders, promotion criteria, rubrics) and cites each with its retrieval date (`core/ops/sources.md`). Only without one does it use the generic guidance, and it says so.
- **Generic guidance:** `modules/professional-base/guidance.md`, read before drafting any output it covers.
- **Evidence, not surveillance:** a statement about a person's work cites what it rests on. Activity counts alone are never presented as a judgment of performance.
- **Private notes stay private:** manager-only notes are kept apart from anything the person will see.

## Chat output

Every report, briefing shown in chat and request for input from the professional modules follows one layout, so it can be scanned:

- **Headings and breaks:** a heading per section, a sub-heading per person, meeting or group, and a `---` rule between people or meetings. Short lines and bullets; a table when items share several fields.
- **The header** shows each source's status with its label and emoji, and when the context was gathered (`core/ops/sources.md`).
- **One emoji set,** on headings and status labels, always beside words, never instead of them:

| Emoji | Meaning |
|---|---|
| 🗓️ | Agenda, meeting, date |
| 📝 | Proposals, notes, what was written |
| ✅ | Done, written, source returned |
| 👀 | Looks done: confirm to close |
| ⚠️ | Needs attention: at risk, past due, warning, source errored |
| 🚫 | Blocked, permission denied |
| 🔌 | Source not connected |
| ➖ | Checked and empty |
| 🔒 | Private: for the user only |
| 🧵 | Thread |
| 🔁 | Carried forward |
| 📌 | Top priority |
| 💡 | Suggestion or recommendation |
| ❓ | Your input needed |

- **Input requests come last,** under "❓ Your input", numbered, each standing on its own with the recommendation first, and how to reply.
- **Outward messages** (drafted messages, notifications) stay light: at most a heading emoji and a few status lines, with no private content.
- **`output.emoji`:** `status` keeps only the status labels' emojis; `off` uses none. `output.style` sets the shape of the body.

## Operations

- `Operation: person-add <name> [identifiers]`: `modules/professional-base/ops/person-add.md`.
- `Operation: person-remove <person> [date]`: `modules/professional-base/ops/person-remove.md`. Marks the person former; never deletes the page.
- `Operation: person-review`: `modules/professional-base/ops/person-review.md`. Recommended monthly, as a scheduled `Routines/` job.
- `Operation: role [list | add <name> | change <role>]`: `modules/professional-base/ops/role.md`. Role pages, their changes and who holds each role.
- `Operation: work-setup [step]`: `modules/professional-base/ops/work-setup.md`. The guided first setup for the options in `work-options`, resumable from `Work/Setup.md`.
- **Hooks for other modules:** a module may hook `person-add` and `person-remove` to add its own steps (Meeting Cadence sets up the 1:1 series; People Management starts a baseline). They run after this module's steps, in module-index order.

## Scripts

Run as `<python command> -E -P _2b/framework/modules/professional-base/scripts/<name>.py <command> --vault <vault root>` (`core/ops/tooling.md`):

- `people.py`: `index`, `resolve <identifier>`, `check`, `touch <page> <type> [--date YYYY-MM-DD]`, `link <page> <field> <other page> [--remove] [--dry-run]` (`--remove` moves a manager or report link to the previous- fields on both sides).
- `roles.py`: `list`, `show <role>`, `examples`, `add <id> --name N [--example E] [--description D] [--visibility V] [--dry-run]`, `change <role> --file <changes> [--date D] [--dry-run]`, `changes --since D [--role R | --person P]`, `check`.
- `workhours.py`: `effective <page>`, `elapsed <page> <from> <to>`, `show <page> <time>`.
- `shared_doc.py`: `sections <dump>`, `next <dump> --section <path> --content <file> --allowed <section> [--allowed <section>]...`, `guide <dump> --version <n> --content <file> [--title <heading>]`, `insert <dump> --outline <file> (--into | --before | --after <section> | --end) --allowed <section>...` (creates a new section tree, such as an occurrence with its sub-sections). A local page also takes `--vault <vault root>`, and the script writes it itself, only if it hasn't changed since it was read.

## Hooks

- **Prep (`prep-meetings`, Meeting Cadence):** role changes since the previous occurrence become topic lines for the 1:1, `modules/professional-base/hooks/role-changes.md`.
- **Health (check 6):** `people.py check --vault <vault root>`. It reports relationships set on one side only, links to missing pages, an identifier on two pages, unknown roles, role pages (missing, empty, references that aren't registered sources, items without an ID, lines the page format doesn't read), unverified identifiers waiting and settings errors. Fixes are offered one at a time and written only on a yes.
- **Review:** list unverified identifiers waiting and one-sided relationships, and say whether a `person-review` is due (none in the last 30 days, or the scheduled job's date has passed).
- **Publish:** Vault Publishing always leaves out `Work/`, and leaves out any person page without a `visibility` its audience allows. Personal CRM's own publish rules apply to what's left.
- **Archive:** a former person's page may be archived like any page. Their data under `Work/` stays with the module that owns it.

- **Recommended plugins:** none beyond Personal CRM's.
