---
name: meeting-transcript-ingestion
title: Meeting Transcript Ingestion
version: 2.2
kind: standalone
requires: []
folders: []
operations: [ingest-meeting]
load-before:
  paths: []
hooks:
  ingest: module.md
always:
  - "Ask about redaction or exclusion before writing any meeting transcript into the vault."
scaffold: [Raw/_Meeting Transcript Template.md]
commands:
  - {"name": "ingest-meeting", "args": "<transcript file | paste>", "description": "Ingest a meeting transcript: summary, participants, decisions and action items"}
---

# Meeting Transcript Ingestion

**Module version: 2.2**

**Use case:** capturing full meeting transcripts from external recording/note tools (Krisp, Granola, Google Meet/Gemini, etc.) as a source type, then extracting participant links, decisions, and action items so a transcript's content reaches the rest of the wiki rather than sitting as one large unlinked file.

- **Folders:** no new top-level folder — meeting transcripts land in the existing `Raw/` as `R - <Meeting title or topic> (<date>).md`, distinguished by a third `source-type: meeting-transcript` value alongside `article`/`video`. Template: `Raw/_Meeting Transcript Template.md` (see `modules/meeting-transcript-ingestion/templates.md`).
- **Frontmatter additions (meeting-transcript source-type only):** `meeting-date`, `platform` (`krisp` / `granola` / `google-meet` / `other`), `participants` (wikilinks to `Contacts/`/`People/` where they exist — bare names otherwise, never auto-created), `duration` (optional).
- **Ingestion tier:** manual export/paste only — export the transcript from the source tool and paste/drop it in; never fabricate missing content, same rule as the video-ingest fallback. Tool-specific pull (a tool's API/MCP) and push (a tool's webhook) integrations are named as future tiers, not built — a push tier specifically needs its own human-review gate before it could ever write to `Raw/` unattended. At least one common tool class (summary-only meeting-notes products with no transcript API) has no automation path at all by design — manual paste is a permanent tier there, not a temporary gap.
- **Participant-linking convention:** speaker names are resolved against `Contacts/` (Personal CRM) or `People/` (Team/Org KB), whichever is active, and wikilinked; unresolved names stay bare mentions — never used to silently create a new page.
- **Decision/action-item extraction (confirm-then-place):** decisions become their own atomic claims, same jigsaw discipline as any source. Candidate action items are scanned separately; if found, the full list is presented for the user to confirm/drop, then each confirmed item is placed as its own `Projects/` Idea-column card or grouped into one per-meeting follow-up card, per the user's choice. Nothing auto-creates. 
- **Cross-module hand-off, not ownership:** updates core Projects, and whichever of Personal CRM or Team/Org KB is enabled, with what the transcript surfaced.
- **Tags:** none beyond `#type/source`, differentiated by `source-type: meeting-transcript`.
- **Operations:** `Operation: ingest-meeting <transcript file|paste>` — meeting-specific entry into core `ingest`, replacing its step 1 with: input → ask about redaction, then write to `Raw/` → Summary → participant-linking → decision/action-item extraction → index updates.
- **Boundaries addition:** ask about redaction/exclusion before writing anything — a raw transcript can carry sensitive content the article/video pipeline never has to consider. No automated pull/push tier, if ever built, writes to `Raw/` without an equivalent human review gate.
- **Recommended plugins:** none required beyond core; Bases/Dataview once volume justifies querying by participant/platform/date.
