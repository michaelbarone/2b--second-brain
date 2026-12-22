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

None of its own. `Work/` is created empty; each professional module adds its own subfolder.

## Contact fields

Added to Personal CRM's `Contacts/_Template.md` (either variant), after its own fields, as `core/templates.md` says. Leave a field empty when it isn't known; never guess one.

```markdown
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
teams: []
projects: []
stakeholders: []
person-status: active  # active / former
departed:              # YYYY-MM-DD, set once when the person leaves, never overwritten
visibility: private
```

`last-<type>` fields (e.g. `last-1on1`) are added by `people.py touch` when first written, not in the template.

## The user's own page

A contact page for the user, with `self: true` added to the fields above. Modules that need it add their own sections, such as goals or a career record.
