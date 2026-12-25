---
name: people-management-cadence
kind: module-reference
module: people-management
load-before: Operation: prep-meetings or wrap-meetings for a 1:1 with a timeline person (or the user's own 1:1 with their manager)
---

# People Management: in Meeting Cadence's prep and wraps (hooks)

Part of People Management: read `modules/people-management/module.md` first.

## wrap-meetings

For a 1:1 whose person has a timeline (or the user's own 1:1 their manager leads):

1. **Timeline:** `people_mgmt.py timeline build --person <page> --calendar <file>` with the series' recent events, then `timeline snapshot --person <page> --dump <record> --checked <export> --date <the meeting's date>` for the occurrence just wrapped (any date in a weekly occurrence works; pass `--date`: the wrap has usually already added the next occurrence; without it, the newest occurrence up to today is used). A wrap recorded for a 1:1 counts it as held on the timeline, as in the prep.
2. **Facts** the wrap learned (a reschedule, time off) are written directly with `note add`.
3. **Judgments, only when one clearly came up** (a win, a concern, a piece of feedback given or received): one `person-note` proposal each in Wrap Review (`cadence.py review add`), with its citation and visibility, applied on approval with `note add --approved`. Most wraps propose nothing; nothing is gathered for its own sake.

## prep-meetings

For the same meetings, in the private part of the briefing: the person's flags (`people_mgmt.py flags --person <page>`) and at most two suggested notes drawn from the prep's own material, each written only if the user picks it. After a note is written during prep, add "Note written for <person>: <kind>" to the briefing's "Changed since you last saw this" list.
