---
name: meeting-cadence-1on1-other-leads
kind: module-reference
module: meeting-cadence
load-before: preparing, checking or wrapping a 1:1 the other person leads
---

# Type: 1:1 the other person leads

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

The user's own manager, and skip-level 1:1s upward at a lower cadence. The other person owns the agenda and usually the document; the user prepares answers and raises their own topics.

## Record

- **Their document** (`record.owner: other`): the agent **never** writes their questions, their notes or anything else of theirs, and writes **only** the user's own answers and topics, after explicit approval. No agent guide is added to someone else's document.
- **Section map:** set when the series is created. `cadence.py section-map propose` reads the document and proposes whose each section is, the user confirms, `section-map save` stores it. Every run that reads their document starts with `section-map check` (skipped, and `section-map` says so, when it's kept as a link only): it returns the sections the user may write (`allowed`) and this week's occurrence, or stops when the layout changed, and the run asks the user and saves a new map. If they use this framework too, their document follows the 1:1 template and the map follows its ownership rules.

| Part | Whose | Agent may write |
|---|---|---|
| Their questions for the meeting (often one heading each, tagged with a thread) | Theirs | No |
| The answer under each question | The user's | Approved text only |
| Their notes | Theirs | No |
| The user's own topics and notes | The user's | Approved text only |
| Their running thread record and closed or parked threads | Theirs | No, read only |

- **Focus responsibilities:** never written to their document. The user's own list (agreed with their manager) is kept in a "Focus responsibilities" section of the user's own contact page with `cadence.py focus --page <own page>`, private; the same for a report who leads their own document, on that report's contact page.
- **Their document, not touched:** when they keep one the user won't read or write (or can't reach), its URL is kept as `record.their-doc`, a link only, and the user's own notes go in a local page. The link is shown at the top of the local record and in each briefing; no section map is kept.
- **No document of theirs:** a local page (the default) or a shared document from the `1on1-own-doc` template, with "Support needed" and "Feedback requested" (written as Professional Base's guidance describes).

## Audience preferences

What this person wants from answers, kept in a private section of their contact page so every output for them uses it, with the meetings it came from, and proposed for update at a wrap when new evidence appears (approved like any write). Defaults offered at setup, to keep, change or drop:

1. Answer first, headline first; extended context goes to the meeting or a separate note.
2. A few consistent metrics, each with current versus target and whether it's on track, the same way every time.
3. Commitments and next moves against their dates: what landed, what slipped, the new date.
4. Goals with milestones and success criteria; anything that displaces a goal raised explicitly.
5. Say up front whether it's for discussion or a decision; for approvals, only the real decision points.
6. Artifacts the agenda mentions linked a business day ahead.
7. The user's own topics phrased as raising or informing, not demanding.

**Metrics:** the series' `metrics` from the shared list plus its `own-metrics`, each read live from where it lives and never estimated.

## Prep additions

1. Read the document through the section map: this occurrence's questions and what's under each (empty or answered), their notes, the user's notes, last occurrence's unanswered questions, their thread record.
2. Find the meeting on the calendar; if it already happened, offer the wrap instead.
3. Gather evidence for each question and each of the user's next moves since the last occurrence: library items, tracker items, direct messages with the person, the series' sources and live metrics.
4. Report: readiness (questions answered, anything overdue, artifacts mentioned but not linked); each question with what's written, what's missing against the audience preferences, and a **draft answer** in their format, leaving good answers alone; the user's commitments and next moves, overdue first; suggested topics ranked by how visible they are to this person; threads not on this week's agenda, one line each; what they asked for last time; and **context from standing groups**, labelled with its group and never drafted unless the user picks it.
5. Write only approved text, only into the sections `section-map check` allows.
6. Tracker candidates (unanswered questions, the user's next moves and commitments, the user's own topics) at this series' priority, by default the highest, through Follow-up Tracker when enabled.

## Wrap additions

Nothing is written to their document. Proposals go to Wrap Review, for the private tracker only, and each says so: new asks as to-dos at the series' priority, decisions as aware items, settled items as "looks done" with evidence. Audience preferences proposed for update when the meeting showed something new.

**Thread timeline,** on request: one thread's record, every occurrence's question about it with the user's answers, and the library meetings that discuss it, as one dated timeline with citations. **The user's own goals** live on the user's page; where this document has a goals section, the section map says so and progress is drafted there like any answer.
