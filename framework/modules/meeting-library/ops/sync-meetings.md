---
name: sync-meetings
kind: module-op
module: meeting-library
load-before: Operation: sync-meetings
commands:
  - {"name": "sync-meetings", "args": "[--since <date>]", "description": "Pull new meetings from the calendar and transcript tools into the library and summarize them"}
---

# Operation: sync-meetings [--since <date>]

Part of Meeting Library: read `modules/meeting-library/module.md` first.

Adds only what is new. Runs once per session before any module reads meetings, on a schedule (`Operation: schedule add`; a morning run and one after the day's meetings suit most people), or by hand. `--since` backfills, for example after adding a series; nothing is ever added twice. Needs Python; without it, say so and stop.

1. **Check the sources:** the calendar and each transcript and notes source the active series use, one minimal read each (`core/ops/sources.md`, Check access first). Without the calendar, cloud sync stops and says so; files the user hands over still go through step 4.
2. **Window:** `library.py window [--since <date>]`. The first sync looks back `sync.first-window-days`; later ones start `sync.overlap-days` before the last, so late recordings and notes are caught.
3. **Pass 1, classify, metadata only:** list the window's calendar events and the transcript and notes items (title, start, end, attendees, event and recurring IDs, item ID, source, the first lines at most), save them as one JSON list and run `library.py match --items <file>`. Each result keeps the item's end, recurring ID and attendees for the `add` that stores it; adding again to a stored meeting fills its empty fields (end, event and recurring IDs, project, attendees), listed as `filled`.
   - Matched with high confidence: go on.
   - Low confidence, or no series (with the fallback's guess): ask in one batch, each item standing on its own with the recommendation first: for a low-confidence match, confirm or correct the series; for an unmatched meeting, track meetings like it (`meeting-series add`, then match again), keep just this one (stored under `handed-over/`), skip it, or never ask again (added to `ignored` through `Operation: config meeting-library`). Record every answer but "never ask again" with `library.py offered` (`--answer track|keep|skip|later`), so the same meeting isn't asked about again (`later`: again once a week has passed since the answer); `match` marks those `"ask": false` and leaves them out of `unclear`.
   - Holiday and time-off events (`day-off-event`) are not meetings: never asked about or stored. A meeting on a day off (`day-off`) is stored only when a recording or notes turn up; otherwise it's left out, not marked missing.
   - Unattended: the questions go to `Routines/Pending.md` and nothing of those items' content is read.
   - Ignored and rejected items are skipped; items already stored only get new files.
4. **Copy:** for each meeting to keep, fetch its transcript and notes through their connectors into temporary files and run `library.py add --meta <file>` with the meeting's details and files (kind `transcript`, `notes` or `other`, source, item ID, modified date). A series meeting with no recording or notes yet is added without files, so it's retried. When `add` reports `new-versions`, list its `outputs-to-review` for the user.
5. **Pass 2, summarize,** oldest first, each meeting in `needs-summary`: read its files (`library.py show <meeting> --files`), write the summary JSON as `module.md` describes, and run `library.py summary <meeting> --file <file>`. If it lists problems, fix them and run it again. A meeting that turns out to be a different one (a group call at the same time) goes to `reject-meeting` instead.
6. **Decisions:** for series with `offer-decisions` and Team / Org Knowledge Base enabled, offer the decisions found as one list for `Decisions.md`, each with its citation, written only on a yes and only where the meeting's visibility allows that page.
7. **Finish:** `library.py finish`. It marks series meetings past `sync.retry-days` with nothing found as `no-recording`, records the window, and returns what's left. Meetings not reached stay unfinished and are offered next time.
8. **Report briefly:** the source-status header, then added, summarized, unfinished, waiting for a recording, marked no-recording, unclear owners to settle, and any outputs to review. With Professional Base enabled, use its Chat output layout.
