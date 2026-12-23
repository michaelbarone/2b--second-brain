---
name: prep-meetings
kind: module-op
module: meeting-cadence
load-before: Operation: prep-meetings
commands:
  - {"name": "prep-meetings", "args": "[day | series | person | all | next-week]", "description": "Prepare for meetings: records made ready, context gathered, proposals and a private briefing"}
---

# Operation: prep-meetings [day | series | person | all | next-week]

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first, then the type file of each meeting being prepared.

Runs in the morning on its schedule, or on request for a day (default today), one series or person, every active series, or next week. Unattended, it prepares everything, writes nothing private, and queues the proposals in `Routines/Pending.md` with a minimal notification.

1. **Plan:** list the day's calendar events (title, start, end, event and recurring IDs, attendees) into a file and run `cadence.py plan --calendar <file> [--date D | --next-week] [--series K]`. It gives each meeting's series, occurrence name, window (since the last occurrence that actually happened, at most `rhythm.lookback-weeks`), whether that occurrence was wrapped, the sub-meeting for a standing group, and the check and wrap trigger times. Add the triggers through core scheduling (`core/ops/schedule.md`) unless they exist.
2. **Health and access:** check every source the series need (the calendar, the record's platform, the tracker, chat, the series' sources; `core/ops/sources.md`). With the user present, say what can't be reached and ask before continuing with less; unattended, carry on and say what was missing.
3. **Sync the library** once per run (`sync-meetings`), so recent meetings are summarized.
4. **An unwrapped previous occurrence:** run its topic check first (`wrap-meetings` steps 3-4 for that occurrence), or, unattended, queue it.
5. **Make the record ready** (types with a record the user owns): read it through its connector into a dump (for Google Docs, also its markdown export, which shows ticks), run `cadence.py occurrence --series K --date D --dump <dump> --checked <export> --out <file>`; if it returns `step: year`, insert the year (`shared_doc.py insert ... --allowed <year>`), read again and rerun; then insert the occurrence with `shared_doc.py insert <dump> --outline <file> --<place mode> <place path> --allowed <allowed>`. Make each call exactly as given, read again, repeat until done. If the previous occurrence's ticked items were carried anyway, `cadence.py uncarry` lists them; remove them only on a yes. With the work review on, run the tracker query (each item with its key, link, summary, status, status category, priority, days since its status category changed, flagged, resolved date), `cadence.py work-review --series K --items <file> --since <window from> --scope <what it covers> --out <file>` and write it with `shared_doc.py next` to the occurrence's Work review. Structural writes only: no content from private sources at this step.
6. **Gather context** for each meeting from the window: the last occurrence's notes and summary (`library.py query --series K --since <from>`), direct messages with the people since then, open tracker items and imported reminders for them (Follow-up Tracker), Meeting Library items involving them (`library.py query --person`, each with its visibility and `from-1on1-of` mark), and the series' extra sources: for an entry with `look-for`, what matters in it for this series; with `mode: state`, its current state too (open rows, unanswered questions, dated items due before the next occurrence), otherwise only what changed since the window start. Goals come from `cadence.py goals --checked <export>`, with each goal's criteria met and open and its flags; for a report with focus responsibilities, `cadence.py focus` shows the list.
   Then the `prep-meetings` hooks of enabled modules add their parts (Professional Base: role changes since the last occurrence as "Role change" topic lines, proposed for the user's topics; People Management: the person's flags and up to two suggested notes, private).
7. **Reconcile** each item: done, already tracked (in the record, the tracker or a work item) or untracked. Only untracked items are proposed.
8. **Report** in chat as `module.md` describes, plus each type's additions, with one numbered proposal list. Write only the items the user picks, each with `shared_doc.py next` to its owned section (`write-allowed` from `occurrence`, or the section map's `allowed`), work-item keys linked first (`cadence.py links`).
9. **Save the briefing:** the report as markdown with `cadence.py briefing save --series K --date D --file <file>`, and record the run with `cadence.py run record --series K --kind prep --occurrence D`. After any follow-up action in the session, collect what changed (each enabled module adds its lines: tracker changes, notes written, a source checked again), save with `briefing save --changed <file>`, and only then show the briefing again.
