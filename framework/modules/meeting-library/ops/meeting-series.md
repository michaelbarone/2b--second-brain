---
name: meeting-series
kind: module-op
module: meeting-library
load-before: Operation: meeting-series
commands:
  - {"name": "meeting-series", "args": "[add | change | close | list]", "description": "Add, change, close or list the meeting series the library keeps"}
---

# Operation: meeting-series [add | change | close | list]

Part of Meeting Library: read `modules/meeting-library/module.md` first.

Series live in `_2b/config/meeting-library.json` and change only through `Operation: config meeting-library` (`core/ops/config.md`), shown as one preview and written on the user's yes. Meeting Cadence's series setup uses this operation for the library part and adds its own settings in its own file.

- **list** (the default): each series with its key, name, type, visibility, match rule, status and its number of meetings (`library.py status`, `index.json`).
- **add:** propose an entry from a meeting the user names or a calendar event:
  1. **Key and name:** a short key (`sprint-retro`, `1on1-sam`) and the citation label ("Sprint Retro", "1:1 with Sam").
  2. **Type:** one of the six; suggest the attendee fallback's guess.
  3. **Match:** the recurring event ID when there is one; otherwise words from the title (`exact` for a short title that appears inside other titles) and the attendees.
  4. **Visibility:** `private` unless the user chooses `contained:<group>`, `shared:<context>` or `org`; check it with `visibility.py check` and offer to add a missing context through `Operation: config sources`.
  5. **Sources:** the registered source or set its transcripts and notes come from; recommend registering any that aren't.
  6. Optional `project`, `not-before`, `offer-decisions`.
  Then offer `sync-meetings --since <date>` to backfill its meetings.
- **change:** edit fields of one series. A changed visibility applies to new meetings; for the series' stored meetings, ask, and on a yes run `library.py relabel --series <key>`, which relabels them and their summaries. A wider label shares past meetings more widely, so say which meetings it reaches.
- **close:** set `status: closed`. It's no longer matched; its meetings stay and remain queryable. The key is never reused.
