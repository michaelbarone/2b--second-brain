---
name: personal-crm-relationships
title: Personal CRM / Relationships
version: 3.4
kind: standalone
requires: []
folders: [Contacts/]
operations: [log-interaction]
load-before:
  paths: [Contacts/]
hooks:
  review: module.md
  plan-day: module.md
  publish: module.md
always:
  - "Interaction log entries are append-only, never edited."
setup:
  - {"key": "crm-log", "ask": "Log interactions on each contact's page, or as separate pages in Interactions/? Separate pages suit group meetings or high volume.", "options": ["per-contact", "interactions-folder"], "default": "per-contact", "folders": {"interactions-folder": ["Interactions/"]}, "scaffold": {"interactions-folder": ["Interactions/_Template.md"]}}
scaffold: [Contacts/_Template.md]
commands:
  - {"name": "log-interaction", "args": "<contact> <notes>", "description": "Log a dated interaction with a contact and update when you last spoke"}
---

# Personal CRM / Relationships

**Module version: 3.4**

**Use case:** tracking people and the relationship/interaction history with them — this makes the people layer primary rather than supporting.

- **Folders:** `Contacts/` — one page per person (frontmatter: `type: contact`, `relationship`, `last-contact`, `cadence`, `strength`, `bridges` [optional — which of the user's own other social/professional clusters this contact connects to]).
- **Relationship strength:** a qualitative `strength` field (cold / warm / hot / close) tracks connection health over time, distinct from and complementary to the plain `cadence` field — `cadence` says how often to check in, `strength` says how the relationship is actually doing.
- **Bridging convention:** `bridges` is a second, independent prioritization axis alongside `strength` — a manually-set field, not a computed network score. A contact connecting two otherwise-separate parts of the user's own network can be worth prioritizing even at low `strength`, since bridging position (not tie warmth) predicts access to genuinely new information.
- **Relevance-triggered follow-up convention:** alongside cadence-based reminders, a follow-up prompt gets added to a contact's existing follow-up list whenever something specifically relevant to them comes up — a lightweight capture habit, not a computed schedule.
- **Tags:** `#type/contact`.
- **Per-contact structure (default):** an interaction log (dated, append-only) and a follow-up list on each contact page.
- **Alternative for high-volume or multi-person tracking:** if a vault's interaction volume is heavy, or interactions frequently involve multiple contacts at once (e.g. group meetings), switch to a separate `Interactions/` folder — one atomic note per interaction event, named `<YYYY-MM-DD> - <topic or main contact>` (frontmatter: `date`, `people` as wikilinks to every contact involved, `method`, `summary`, `follow-up`) instead of an inline log section. This trades simplicity (one file per contact, works with zero tooling) for queryability (Bases/Dataview can filter across all interactions directly, and one interaction can link multiple contacts instead of being duplicated or arbitrarily owned by one). Needs an extra sync step to keep each contact's `last-contact` updated from the newest linked Interaction note. The vault's variant is `crm-log` in `## Vault config` (`per-contact`, the default, or `interactions-folder`), chosen at setup; don't mix. Templates for both: `modules/personal-crm-relationships/templates.md`. Switching later goes through `Operation: config crm-log`, which offers to convert existing entries.
- **Operations:**
  - `Operation: log-interaction <contact> <notes>` — append a dated entry to the contact's interaction log (default variant) or create a new `Interactions/` note linking the relevant contacts (alternative variant), update `last-contact`, and surface any follow-up the user flags.
    - **Details:** the first argument is the contact's page name; if it's unclear where the name ends and the notes begin, ask. The date is today unless the notes give one. A contact with no page yet gets one from `Contacts/_Template.md`, with only what the notes say (anything unknown stays empty). Interaction pages are named as above even if the vault's own template predates that rule.
- **Deadline hook:** contacts overdue against their stated `cadence` surface in both the core `review` operation's deadline sweep and `Operation: plan-day`'s morning synthesis, alongside due dates.
- **Publish behavior:** `Contacts/` and `Interactions/` are excluded from Vault Publishing exports by default; `publish`'s setup asks before including them. If they're included, a contact page exports only its name and `relationship`; its interaction log, follow-up list, `cadence`, `strength`, `bridges`, `last-contact` and any contact details never do, and `Interactions/` notes never do. Links to unexported contacts become "[unpublished note]" like any other. Because a person's name can also appear as plain text, `publish`'s leak check lists every place an excluded contact's name or alias appears in the export, and the user decides each one: keep it, replace it with a role (e.g. "a colleague"), or mark the page it comes from `publish: false`.
- **Boundaries addition:** interaction log entries are never edited after the fact, only appended to — same append-only rationale as `Wiki/Log.md`.
- **Recommended plugins:** Templater (quick-capture interaction logging via command palette, per source), Bases/Dataview (follow-up/cadence dashboard: overdue contacts, upcoming birthdays).
