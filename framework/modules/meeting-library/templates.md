---
name: meeting-library-templates
kind: module-reference
module: meeting-library
load-before: creating any Meeting Library page, or scaffolding the module
---

# Meeting Library: page templates

Part of Meeting Library: read `modules/meeting-library/module.md` first.

## Scaffolded pages

- `Raw/_Meeting Transcript Template.md`: Meeting transcript, below.

Its own pages are Raw sources and the library under `Work/Meetings/`, which the script writes and which is outside the Wiki layers, so it adds no section to `Wiki/Index.md`.

## Templates

### Meeting transcript: `Raw/_Meeting Transcript Template.md`

Written by `Operation: ingest-meeting` after the redaction question, as `R - <Meeting title or topic> (<date>).md`. With Research's `research-sources: raw`, its source fields are added here too.

```markdown
---
type: source
created:
updated:
tags: [type/source, status/active]
aliases: []
source-type: meeting-transcript
meeting-date:    # YYYY-MM-DD
platform:        # krisp / granola / google-meet / other
participants: [] # [[<Contact or Person>]] where a page exists, bare names otherwise
duration:        # optional
---

# R - <Meeting title or topic> (<date>)

<The transcript's full text as exported, with only the redactions the user asked for. Never edited after creation.>
```
