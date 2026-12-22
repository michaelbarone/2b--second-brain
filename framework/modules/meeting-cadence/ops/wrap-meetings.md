---
name: wrap-meetings
kind: module-op
module: meeting-cadence
load-before: Operation: wrap-meetings
commands:
  - {"name": "wrap-meetings", "args": "[meeting | since-last]", "description": "Close out meetings: post-meeting update, topic check, the next occurrence, follow-ups and message drafts"}
---

# Operation: wrap-meetings [meeting | since-last]

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first, then the meeting's type file.

Runs on its trigger (`rhythm.wrap-minutes` after each series meeting), at the end of the day for anything missed (`since-last`: every series meeting since its last wrap, oldest first), or on request.

**Every proposal goes to Wrap Review** (`module.md`): `cadence.py review add` with the meeting, its citation, the kind, exactly what would change and where, and why. With the user present, show the new proposals in chat as well; their answers there are applied and recorded with `review decide`, the same as answers given later. Unattended, one line goes to `Routines/Pending.md` pointing to the file. With `wrap.auto-add-tracker-items: true`, tracker items are added directly (`tracker.py add`) and listed for correction instead.

**First, clean Wrap Review:** check each pending proposal against the record, the tracker and the library, and clear the ones that resolved themselves with `review clean --file <ids and reasons>`; offer cleanup or archive for any it marks `propose-cleanup`.

1. **Intake:** `sync-meetings` so the meeting is in the library and summarized. With no recording or notes yet, carry nothing, say so, and leave it for the next wrap; never guess what was said.
2. **Post-meeting update:** propose what's missing from the occurrence's section, from the summary (the transcript only where a line is too thin): new goals, goal progress and status, talking points to follow up, action items with owners (an owner the summary marks `unclear` is asked), notes. Each item marked with its source, as `record-update` and `goal-update` proposals; written only when approved, only to owned sections.
3. **Topic check:** `cadence.py carry --series K --date D --dump <dump>` lists the open topics; the user sorts each (covered, partly with a reworded remainder, not covered), in chat or as `carried-topic` proposals. For a missed occurrence use `--missed` and propose one neutral line for its notes.
4. **Build the next occurrence:** `cadence.py occurrence` for the next date and `shared_doc.py insert` (goals and open action items carried), then the carry result with `carry --decisions <file> --next <date> --out <file>` written to its My topics with `shared_doc.py next`.
5. **Goal tracker** (1:1 records): `cadence.py goals --series K --dump <dump> --out <file>`, written to the year's Goal tracker with `shared_doc.py next`.
6. **Follow-ups:** with Follow-up Tracker enabled, `tracker-item` and `thread-note` proposals (new items with owners, thread notes) and "looks done" with evidence (`tracker.py looks-done`, which only marks; the user closes). Without the tracker, `follow-up` proposals.
7. **Message drafts** where the series has `messages` on (a recap, or reminders for the other person), never for excluded people, as `message-draft` proposals; sent only on an explicit "send".
8. **People Management** snapshot when that module is enabled.
9. **Record:** `library.py used <meeting> --by <record>` for the meeting, and `cadence.py run record --series K --kind wrap --occurrence D --meetings <meeting>`. Report briefly in the Chat output layout.
