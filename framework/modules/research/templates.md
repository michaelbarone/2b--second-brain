---
name: research-templates
kind: module-reference
module: research
load-before: creating any Research page, or scaffolding the module
---

# Research: page templates

Part of Research: read `modules/research/module.md` first.

## Scaffolded pages

- `Bibliography.md`: Bibliography, below. Always scaffolded.
- `Sources/_Template.md`: Source page, below (only with `research-sources: sources-folder`).
- No new file with `research-sources: raw` (the default): the source fields below are added to the core `Raw/_Template.md` instead, and to any module's Raw variant template in the vault (e.g. `Raw/_Meeting Transcript Template.md`).

## Source fields

The fields this module adds to a source. With `research-sources: raw` they go in Raw source frontmatter, after the core fields; with `research-sources: sources-folder` they go on the `Sources/` page.

```markdown
credibility:     # primary / secondary / tertiary, peer-reviewed y/n
rating:
intent:          # why this source was pulled in, e.g. background / for manuscript X
year:
cited-by: []     # back-references; explicit in citation-heavy vaults
self-interested: # optional: true when the source speaks for itself or its maker
recheck-after:   # optional: days before its volatile facts must be re-captured
```

## Templates

### Source page: `Sources/_Template.md`

Only with `research-sources: sources-folder`.

```markdown
---
type: citation
created:
updated:
tags: [type/citation, status/active]
aliases: []
credibility:     # primary / secondary / tertiary, peer-reviewed y/n
rating:
intent:          # why this source was pulled in, e.g. background / for manuscript X
year:
cited-by: []
self-interested: # optional: true when the source speaks for itself or its maker
recheck-after:   # optional: days
---

# <Source title>

**Raw capture:** [[R - <Title>]]

<Credibility notes: tier, peer review, and whether the source is self-interested and what it can and can't support on its own.>
```

### Bibliography: `Bibliography.md`

```markdown
---
type: system
created: <today>
updated: <today>
tags: [type/system]
aliases: []
---

# Bibliography

Running reference list, shared by every active flavor. Updated whenever a source is ingested: one entry per source.
```
