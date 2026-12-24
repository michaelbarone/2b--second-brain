---
name: meeting-cadence-project
kind: module-reference
module: meeting-cadence
load-before: preparing, wrapping or closing a project meeting
---

# Type: project meeting

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

Time-bound meetings tied to a piece of work: project syncs, stakeholder reviews, vendor check-ins. Interview loops are not part of this version.

**A project is a context that can hold several series** (`project` names the same context in each), sharing its goals, decisions, threads and sources. Its page, `Work/Cadence/<project>/<project> Project.md` (template in `templates.md`), holds the goals and milestones, decisions, risks and, at the end, the closing summary.

## Settings

`project`, `link` (where it's tracked, optional), `start` and `end`, people with roles (owner, members, stakeholders, guests; outside people recognized by domain through Professional Base), `record` (the project's shared document, the external system's page, or a local page), sources (the tracker project or epic, the channel, its documents), visibility (`shared:<project>` by default, stricter for sensitive work), `variant` (`full` or `standup`).

## Record

The `project` template, one section per occurrence: Goals and milestones, Status since last time (the work review plus what landed and what slipped), Decisions (dated; offered to Team / Org Knowledge Base's `Decisions.md` when visibility allows), Risks and blockers (with owner), Action items (rolling list, carried), Open questions (carried until answered), Notes. The `standup` variant: Since last time, Next, Blockers, Action items. The agent writes the sections `occurrence` returns, on approval.

## Prep additions

The project's goals and milestones against dates; the work review of its items; decisions since last time; open risks; stakeholders' asks and, for a stakeholder review, each key stakeholder's audience preferences from their contact page.

## Wrap additions

The post-meeting update goes to the project record on approval; decisions, risks and action items are proposed from the summary; tracker items get the project's thread tag. Decisions and milestones also go to the project page on a yes.

## Closing

Offered when the end date passes, the linked item is marked done, or the user says so. End dates move both ways, so a passed end date only asks "extend or close?". `cadence.py project close` gives the checklist: the series to close, the final summary's sections (outcomes, decisions, items handed off and to whom, threads closed or parked), and the steps. The summary goes on the project page on a yes, threads are closed or parked, each series closed, a linked Projects card offered for closing. The context stays searchable.
