---
name: meeting-cadence-standing-group
kind: module-reference
module: meeting-cadence
load-before: preparing or wrapping a standing group's meetings
---

# Type: standing group

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

A leadership or peer group the user belongs to, which meets in several forms and keeps its discussions within the group. Its visibility is `contained:<group>`.

## Settings

People with roles (organizers, members, the level above the group reports to, guests with why they attend); `charter` (the group's own operating document as a registered reference, read for agenda order, report formats and open items, generic defaults without one); sources (the group's wiki space, workstream status pages, backlog or experiments sheet, notes for meetings with the level above, channels); `thread-prefix`; `sub-meetings`, each a library series with its name, audience, focus and sources.

## Prep focuses

| Focus | Typical sub-meeting | Report sections |
|---|---|---|
| `full-session` | The whole group's regular meeting | Proposed agenda in the charter's order, with presenters and times; what we need to do, answer or follow up; draft talking points; then a separate organizer section for the user only |
| `organizers` | The organizers' own prep | What to organize and align on, ranked; the next session's date and a draft agenda; what an upcoming meeting with the level above needs; where each thread stands; talking points and the user's own commitments |
| `report-up` | Meetings with the level above | Status per workstream in the charter's report format, only from sources and never estimated; asks of the level above, each a discussion or a decision; what's owed to them; direction to confirm; draft agenda and talking points |

**The organizer section** (full session, when the user organizes): what the organizers agreed or are still aligning on, direction from the level above, sensitivities, people to nudge or thank, decisions they want the group to reach, the user's own open commitments, and private raise items for people attending.

## The chain

`cadence.py plan` lists the chain: every meeting of the group since the last meeting of this sub-meeting (at least two weeks back). Prep reads each from its library summary, newest first, with its sub-meeting, decisions, tasks (owner, due) and open questions, plus the user's own tasks and the next meeting of each sub-meeting. Carry-forward runs along the chain: organizers' prep, then the session, then the meeting with the level above.

## Prep additions

Attendees by role, with guests named and why they're there; open group items in the tracker grouped by thread; active and parked threads with their summary, documents and last note; then the sources the sub-meeting reads, since the chain's start (outlines first, full text only when needed). The report says plainly that it's a private prep to copy out, and ends with what wasn't covered and any warnings (no upcoming meeting, chain meetings not yet summarized, items tagged with a thread that doesn't exist).

**Output stays in chat:** nothing is written to the group's documents, channels or sheets in this version.

## Wrap additions

The group's meetings not yet wrapped, oldest first, from their summaries. Every proposal goes to Wrap Review and says the change goes to the private tracker and threads only (Follow-up Tracker): the user's tasks (to-do), things handed to others (waiting), topics to raise with a person (raise), context (aware), priority high or top for a direct ask from the level above; "looks done" for group items a meeting settled, with evidence; thread notes, summaries, status changes and new threads; and what the next meeting in the chain must pick up. Applied only as approved, with each meeting's processed markers recorded (`library.py used --mark cadence-wrap`) so the tracker doesn't process it again.

## Containment

Group material reaches an individual only as a private raise item for the user; it reaches the user's manager only through the user, labelled as group context, drafted only when the user picks it. It never feeds a team ceremony. A new thread is proposed when items keep landing untagged on one topic.
