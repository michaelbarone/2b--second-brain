---
name: meeting-cadence-series-setup
kind: module-reference
module: meeting-cadence
load-before: Operation: meeting-series for a series of a Cadence type; Operation: person-add or person-remove with Meeting Cadence enabled
---

# Meeting Cadence: series setup (hooks)

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

## meeting-series

When Meeting Library's `meeting-series` adds or changes a series of one of the five types, continue in the same preview with its Cadence settings in `_2b/config/meeting-cadence.json` under the same key, written together on the user's yes:

1. **Cadence** (daily, weekly, biweekly, monthly or ad hoc; a daily standup is `daily`, one occurrence per date) and **people** with their roles (report, manager, member, organizer, level-above, guest, owner, stakeholder).
2. **Record:** where it lives (Google Docs, Confluence, local page under `Work/Cadence/<series>/<series> Record.md`, or none) and whose it is. A local page is created by the first prep (`cadence.py occurrence`); a series with `none` keeps no record and its prep skips the record steps.
   - A 1:1 the user leads: offer a new shared document from the 1:1 template, with the agent guide (`agent-guide sync`). Each step only on the user's yes: create it in the series' `doc-folder` (asked once and saved), attach it to the recurring invite, and share it with the person as an editor. Ask whether to keep **focus responsibilities** for the report (`focus: true`, created with the year section).
   - A 1:1 the other person leads: their document if they keep one and the user wants it read and written, mapped with `cadence.py section-map propose`, confirmed by the user and saved with `section-map save`. When they keep one the user won't touch, or can't reach, keep its URL as `record.their-doc` (a link only, never read or written) and put the user's own notes in a local page. With none, a local page (the default) or a shared document from the template with "Support needed" and "Feedback requested". Offer the audience preferences of `types/1on1-other-leads.md` for their contact page.
   - Standing groups keep no record.
3. **Type settings:** metrics (other person leads), charter, thread prefix and sub-meetings (standing group; each sub-meeting is its own library series), project, link, dates and variant (project), kind (`retro`, `standup` for a team standup, `architecture-review`, `planning`, or `custom` with `format` as its agenda sections), format, facilitator, actions posted and work signals (team ceremony).
4. **Work review, messages, style** where they differ from the defaults; extra sources, each with what to look for in it for this series (`look-for`) and whether to review its current state too (`mode: state`).

**change** edits these the same way. **close** also closes the series here (`status: closed`); for the last series of a project, offer `cadence.py project close` first.

## person-add

After Professional Base's steps for a new report (inside `work-setup`, these offers wait for its Meetings step): offer a weekly `1on1-user-leads` series (library series and Cadence settings in one preview), a shared document from the 1:1 template with its agent guide (created in the `doc-folder`, attached to the invite and shared as editor, each on a yes), and the first-1:1 questions from Professional Base's `guidance.md`.

## person-remove

For a leaver: close their series (`meeting-series close`), note in the last occurrence that the document is handed over or archived (on a yes), and keep their briefings and run logs.
