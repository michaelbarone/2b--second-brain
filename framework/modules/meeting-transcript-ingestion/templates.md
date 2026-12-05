---
name: meeting-transcript-ingestion-templates
kind: module-reference
module: meeting-transcript-ingestion
load-before: creating any Meeting Transcript Ingestion page, or scaffolding the module
---

# Meeting Transcript Ingestion: page templates

Part of Meeting Transcript Ingestion: read `modules/meeting-transcript-ingestion/module.md` first.

## Scaffolded pages

- `Raw/_Meeting Transcript Template.md`: Meeting transcript, below.

This module keeps no pages of its own beyond Raw sources, so it adds no section to `Wiki/Index.md`.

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
