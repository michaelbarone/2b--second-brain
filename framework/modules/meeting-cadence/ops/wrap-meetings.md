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

1. **Intake:** `sync-meetings` so the meeting is in the library and summarized. With no recording or notes yet: unattended, carry nothing, say so, and leave it for the next wrap; with the user present, ask what was covered and use only their answers (marked as from them, in chat), still doing the topic check (step 3) and recording the run with `--held` (step 8). Never guess what was said.
2. **Post-meeting update:** propose what's missing from the occurrence's section, from the summary (the transcript only where a line is too thin): new goals, goal progress and status, success criteria agreed, met or changed (each change with its why; `types/1on1-user-leads.md`), talking points to follow up, action items with owners (an owner the summary marks `unclear` is asked), notes. Each item marked with its source, as `record-update` and `goal-update` proposals, and, for a 1:1 the user leads, a `focus-update` when a focus responsibility was agreed, changed or dropped (`{changes: [{action, id or text or role and item, often, why}]}`); written only when approved, only to owned sections (goal updates through `cadence.py goal-apply`, focus updates through `cadence.py focus --file`, then `shared_doc.py next`, or `shared_doc.py insert` when `focus` returns `step: insert`; keys linked with `cadence.py links`).
3. **Topic check:** `cadence.py carry --series K --date D --dump <dump> --checked <export>` lists the open topics; the user sorts each (covered, partly with a reworded remainder, not covered), in chat or as `carried-topic` proposals. For a missed occurrence use `--missed` and propose one neutral line for its notes.
4. **Build the next occurrence:** `cadence.py occurrence` for the next date and `shared_doc.py insert` (goals and open action items carried), then the carry result with `carry --decisions <file> --next <date> --out <file>` written to the user's topics section (the `section` it returns) with `shared_doc.py next`.
5. **Goal tracker** (1:1 records): `cadence.py goals --series K --dump <dump> --checked <export> --out <file>`, written to the year's Goal tracker with `shared_doc.py next` (it reports `done` when nothing changed).
6. **Follow-ups:** with Follow-up Tracker enabled, `tracker-item` and `thread-note` proposals (new items with owners, thread notes) and "looks done" with evidence (`tracker.py looks-done`, which only marks; the user closes). Without the tracker, `follow-up` proposals.
7. **Message drafts** where the series has `messages` on, never for excluded people, as `message-draft` proposals; sent only on an explicit "send". **Recap:** a summary for the group. **Reminders:** per person, a base message (links to the wrapped and the next occurrence) plus reminder lines: what the user explicitly asked for in the meeting (required, first), then the person's own new action items; never the user's own commitments, anything sensitive or material from other sources. `cadence.py messages --series K --file <drafts>` caps them at `messages.max-lines` per person and numbers them across the wrap; "send" sends the base messages, "send 1, 3" adds those lines (`messages ... --send 1,3` gives the texts).
8. **Record** (before other modules' steps, so they see the meeting as held): `library.py used <meeting> --by <record>` for the meeting, and `cadence.py run record --series K --kind wrap --occurrence D --held <the meeting's date> --meetings <meeting>` (`--held` matters for a weekly series, whose occurrence is named by its Monday: the next plan's window starts from the day the meeting was actually held). If the wrap's trigger for this meeting is still waiting (a wrap run by hand, before its time), record it done with `schedule.py done <id> --result "wrapped by hand"` so it doesn't run again.
9. **Other modules' steps:** the `wrap-meetings` hooks of enabled modules (People Management updates the timeline and may propose a `person-note`; Professional Base has none at the wrap, since a role-change topic is carried by the topic check like any other). Then report briefly in the Chat output layout.
