---
name: templates
kind: core-reference
load-before: init-vault's scaffold step; add-use-case; creating a core page (Entity, Concept, Summary, Argument, Raw source, Outputs page, project) when no `_Template.md` exists for it; rebuilding a fixed page (Index, Log, Ecosystem, Board, Directory)
---

# Core page templates and starter pages

What `init-vault` writes when it scaffolds a vault, so every vault starts the same way. Modules add their own in `modules/<slug>/templates.md`, listed in their `scaffold` frontmatter.

**Rules for every template:**
- Write the file at the path given, with today's date for `created` and `updated` in starter pages. In `_Template.md` files leave dates empty.
- Frontmatter follows the kernel's Conventions: `type`, `created`, `updated`, `tags` (with `type/<kind>` and a `status/<state>`), `aliases`, plus the fields shown. Leave a field empty rather than inventing a value.
- `_Template.md` files are never linked to and are hidden from search by the standard app settings; they're the one exception to page-name uniqueness.
- Replace `<angle brackets>`; keep section headings as given, and leave out a section only where the template says it's optional. A starter page's example lines (a sample list item showing the format) stay as they are for the user to replace.
- **Module fields on other templates:** a module's `templates.md` may list fields it adds to a core template (Research's source fields on `Raw/_Template.md`, Competitive Intelligence's on `Wiki/Entities/_Template.md`), or to a template of a module it `requires` (Professional Base's fields on Personal CRM's `Contacts/_Template.md`). The second kind is named in its `templates.md` frontmatter as `extends: [<module slug>/<template path>]`. When writing that template, add the fields of every enabled module that lists some, after the template's own fields. A module whose fields apply only to some pages of a core type ships its own variant instead (`Raw/_Meeting Transcript Template.md`).

## Page templates (`_Template.md`)

### Entity: `Wiki/Entities/_Template.md`

```markdown
---
type: entity
created:
updated:
tags: [type/entity, status/active]
aliases: []
kind:            # person / organization / product / place / other
---

# <Name>

<One or two sentences: who or what this is, and why it matters to this vault.> [[S - <Summary>]]

## Facts

- <Fact.> [[S - <Summary>]]

## Timeline

- <YYYY-MM-DD>: <what changed>. [[S - <Summary>]]

## Related

- [[<Page>]]: <how it's related>
```

### Concept: `Wiki/Concepts/_Template.md`

```markdown
---
type: concept
created:
updated:
tags: [type/concept, status/active]
aliases: []
---

# <Concept>

<Definition in plain words.> [[S - <Summary>]]

## How it works

<Interpretation, each claim cited. No speculation here: open questions go to Wiki/Arguments/.>

## Evidence

- <Claim.> [[S - <Summary>]]

## Related

- [[<Page>]]
```

### Summary: `Wiki/Summaries/_Template.md`

```markdown
---
type: summary
created:
updated:
tags: [type/summary, status/active]
aliases: []
source: "[[R - <Title>]]"
source-type:     # article / video / a module's own type
author:          # [[Entity]] when it has a page
published:       # YYYY-MM-DD, if known
---

# S - <Title>

**Source:** [[R - <Title>]] (<author>, <published>)

## Key points

- <Point, citing the source's block, timestamp or page.>

## Notes

<Anything else worth keeping: methods, figures, quotes with pinpoint citations.>

## Ripple

- Updated: [[<Wiki page>]], [[<Wiki page>]]
```

A serial commentary source adds `read-as-of` and the `## Read (perishable, as of <date>)` and `## Methods (durable)` sections from `core/ops/ingest.md`.

### Argument: `Wiki/Arguments/_Template.md`

```markdown
---
type: argument
created:
updated:
tags: [type/argument, status/idea]
aliases: []
---

# <Question or hypothesis>

## The question

<What's open, unclear or conflicting, and why it matters.>

## What the sources say

- <Claim.> [[S - <Summary>]]

## Speculation

<Allowed here only. Label guesses as guesses.>

## What would settle it

- <Source, test or answer that would close this.>
```

### Raw source: `Raw/_Template.md`

```markdown
---
type: source
created:
updated:
tags: [type/source, status/active]
aliases: []
source-type:     # article / video / a module's own type
source-url:
author:
published:       # YYYY-MM-DD
---

# R - <Title>

<The source's full text, unedited. Never edited after creation.>
```

A video source adds `video-id`, `duration` and `transcript`, and its body follows the video format in `core/ops/ingest.md`.

### Outputs page: `Outputs/_Template.md`

```markdown
---
type: output
created:
updated:
tags: [type/output, status/active]
aliases: []
---

# <Title>

<Conclusion first, in a sentence or two.> [[S - <Summary>]]

## Findings

- <Finding.> [[S - <Summary>]]

## Basis

<What the conclusion rests on, and its limits.>
```

Modules with their own Outputs deliverables write those from their own templates instead.

### Project: `Projects/Board-Tasks/_Template.md`

```markdown
---
type: project
created:
updated:
tags: [type/project, status/active]
aliases: []
status:          # idea / planned / in-progress / blocked / review / done / paused / cancelled
target-date:
---

# <Project>

## Goal

<What done looks like.>

## Milestones

- [ ] <Milestone>

## Cheat sheet

- <Verified fact to work from.> [[S - <Summary>]]

## Notes

- <YYYY-MM-DD>: <progress note>
```

Optional sections (Budget, Punch list, Close-out, phases) are added only when `plan-project` or `close-project` adds them; see `core/ops/projects.md`. Topic boards get the same template in their own task folder when `new-board` creates them.

## Starter pages

### `Wiki/Index.md`

```markdown
---
type: system
created: <today>
updated: <today>
tags: [type/system]
aliases: []
---

# Index

Catalog of every maintained page. Read first on any query.

## Entities

## Concepts

## Summaries

## Arguments

## Outputs

## <Module title>
```

One `## <Module title>` section per enabled module that keeps pages of its own, a shared page such as Research's `Bibliography.md` included (e.g. `## Research`, `## Due Diligence`), in module order. A module with no pages of its own gets none (Meeting Library, for instance, keeps its store under `Work/`).

### `Wiki/Log.md`

```markdown
---
type: system
created: <today>
updated: <today>
tags: [type/system]
aliases: []
---

# Log

Append-only. One line per operation, newest last: `- <YYYY-MM-DD> — <operation>: <what changed, with links>`.

- <today> — init-vault: set up for <purpose, short>; release <release>; modules: <slugs>.
```

### `Ecosystem.md`

```markdown
---
type: system
created: <today>
updated: <today>
tags: [type/system]
aliases: []
---

# Ecosystem

Every tool, subscription, API and integration this vault uses. Reviewed by `Operation: review`. The individual channels, documents and trackers these tools give access to are in the source registry (`Operation: config sources`).

| Tool | Purpose | Cost | Renewal | Status | Notes |
|---|---|---|---|---|---|
```

### `Projects/Board.md`

```markdown
---
kanban-plugin: board
type: board
created: <today>
updated: <today>
tags: [type/board]
aliases: []
---

## Idea



## Planned



## In Progress



## Blocked



## Review



## Done

**Complete**


%% kanban:settings
{"kanban-plugin":"board","list-collapse":[false,false,false,false,false,false]}
%%
```

Cards are list items under a column, linking the project page: `- [ ] [[<Project>]]`. Without the Kanban plugin the file still reads as a checklist per column.

### `Projects/Directory.md`

```markdown
---
type: directory
created: <today>
updated: <today>
tags: [type/directory]
aliases: []
---

# Directory

Every active board. Maintained by `Operation: new-board`.

| Board | Folder | Description | Status |
|---|---|---|---|
| [[Board]] | `Projects/Board-Tasks/` | Default board | active |
```
