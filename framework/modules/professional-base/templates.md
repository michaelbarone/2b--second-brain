---
name: professional-base-templates
kind: module-reference
module: professional-base
load-before: creating or completing a person page; scaffolding the module
extends: [personal-crm-relationships/Contacts/_Template.md]
---

# Professional Base: templates

Part of Professional Base: read `modules/professional-base/module.md` first.

## Scaffolded pages

None of its own. `Work/` is created empty; each professional module adds its own subfolder. `Work/Roles/` is created by the first `roles.py add`.

## Work setup progress: `Work/Setup.md`

Written by `Operation: work-setup`, one line per step, rewritten as steps finish.

```markdown
---
type: work-setup
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
tags: [type/work-setup, status/active]
aliases: []
visibility: private
---

# Work setup

Options: meetings, one-on-ones, follow-ups

1. You and your organization: done 2027-01-04 (own page, organization settings)
2. Sources: done 2027-01-04 (calendar, transcripts)
3. People: to do
4. Roles: skipped 2027-01-04
5. Meetings: to do
6. Daily rhythm: to do
7. Check: to do
```

## Role page

Written by `roles.py`, never scaffolded. Headings are fixed, since the script reads them; items keep their IDs.

```markdown
---
type: role
created: 2026-12-23
updated: 2026-12-23
tags: [type/role, status/active]
aliases: []
role: qa-engineer
visibility: org
---

# QA engineer

What the role does, in a line or two.

## Company references

- `qa-ladder`: Engineering ladder (https://...) (read live and cited; never copied here)

## Core responsibilities

### Daily

- C1 Test items as they reach testing Done when: nothing waits in testing past the agreed time Backup: another QA engineer

### Weekly

### Ongoing

### Per event

- C2 Write a test plan for each release Done when: the plan is reviewed before testing starts

## Extra criteria for senior and lead holders

### Senior

- A1 Sets the test strategy for a product area

## Change log

- 2026-12-23 · effective 2026-12-23 · role page created from the example qa-engineer · why: role set up
```

Empty groups are left out, and the extra criteria section appears only when there are some.

## Contact fields

Added to Personal CRM's `Contacts/_Template.md` (either variant), after its own fields, as `core/templates.md` says. Leave a field empty when it isn't known; never guess one.

```markdown
self:                  # true only on the user's own page
ids: []                # kind:value, e.g. email:sam@example.com, chat:U0123, tracker:sam.lee
ids-unverified: []     # identifiers inferred but not yet confirmed by the user
roles: []              # role IDs from _2b/config/professional-base.json
timezone:              # only when different from the role or organization, e.g. America/Chicago
working-hours:         # only when different, e.g. mon-fri 08:00-16:00
time-off: []           # date ranges, e.g. 2026-12-24..2027-01-02
manager:               # [[<Contact>]]
previous-managers: []
reports: []
previous-reports: []
matrix: []
teams: []              # team names or IDs, not page links
projects: []           # project context IDs (as in Meeting Library), not page links
stakeholders: []
level:                 # the person's level in the company's rubric, when it has levels (People Management)
timeline:              # true: keep a timeline and notes for this person (People Management; reports by default)
timeline-start:        # YYYY-MM-DD, when the timeline starts; empty: the first 1:1 held
timeline-series:       # the 1:1 series key the timeline follows, when it isn't the one that names them
person-status: active  # active / former
departed:              # YYYY-MM-DD, set once when the person leaves, never overwritten
visibility: private
```

`last-<type>` fields (e.g. `last-1on1`) are added by `people.py touch` when first written, not in the template.

## The user's own page

A contact page for the user, with `self: true` added to the fields above. Modules that need it add their own sections, such as goals or a career record.
