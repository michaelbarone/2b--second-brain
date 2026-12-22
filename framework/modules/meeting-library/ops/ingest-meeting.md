---
name: ingest-meeting
kind: module-op
module: meeting-library
load-before: Operation: ingest-meeting; ingesting a meeting transcript as a source
commands:
  - {"name": "ingest-meeting", "args": "<transcript file | paste | library meeting>", "description": "Ingest a meeting transcript into the wiki: summary, participants, decisions and action items"}
---

# Operation: ingest-meeting <transcript file | paste | library meeting>

Part of Meeting Library: read `modules/meeting-library/module.md` first.

A meeting enters the wiki only through this operation, on the user's request. It's the meeting-specific entry into core `ingest`, replacing its step 1; the rest of `ingest` (Summary, the ripple through the wiki, index updates) follows as usual.

- **Input:** a transcript file, pasted text, or a library meeting (`Work/Meetings/<series>/<date> <title>`), whose transcript or notes file is the text and whose `meeting.json` gives the date, attendees and platform.
- **Redaction first:** before writing anything, ask whether anything should be redacted or left out; a transcript can carry sensitive content an article never does. For a library meeting, also check its visibility: a meeting that isn't `org` goes into the wiki only if the user confirms, since wiki pages are shared more widely than the library.
- **Raw page:** write `Raw/R - <Meeting title or topic> (<date>).md` from `Raw/_Meeting Transcript Template.md` (`modules/meeting-library/templates.md`): `source-type: meeting-transcript`, `meeting-date`, `platform` (`krisp`, `granola`, `google-meet`, `other`), `participants`, optional `duration`. The text as exported, with only the redactions asked for; never edited after creation. Never fabricate missing content.
- **Participants:** speaker names are resolved against `Contacts/` (Personal CRM) or `People/` (Team / Org Knowledge Base), whichever is enabled, and linked; unresolved names stay bare mentions, never used to create a page. With Professional Base, resolve through its identifiers first.
- **Decisions** become their own atomic claims, with the same discipline as any source.
- **Action items, confirm then place:** scan for candidate action items; if there are any, show the full list for the user to confirm or drop, then place each confirmed item as its own `Projects/` Idea card, or group them into one follow-up card for the meeting, as the user chooses. Nothing is created without that yes.
- **Hand-off:** update core Projects and whichever of Personal CRM or Team / Org Knowledge Base is enabled with what the transcript surfaced.
- **Library marker:** for a library meeting, record the ingest in its processed markers with `library.py used <meeting> --by <Raw page> --mark ingested`.
- **Tiers:** manual export or paste always works. A tool's pull access goes through `sync-meetings`; any push integration needs a human review before it writes to `Raw/`. Summary-only meeting tools with no transcript access stay manual by design.
