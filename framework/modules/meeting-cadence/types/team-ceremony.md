---
name: meeting-cadence-team-ceremony
kind: module-reference
module: meeting-cadence
load-before: preparing, wrapping or facilitating a team ceremony (retro, architecture review, planning)
---

# Type: team ceremony

Part of Meeting Cadence: read `modules/meeting-cadence/module.md` first.

A recurring team ritual, often with a rotating facilitator: retros, architecture reviews, planning and similar. The prep is the same whether the user takes part or facilitates.

## Settings

`kind` (`retro`, `standup` for a team standup with Since last time, Next, Blockers and Action items, usually with `cadence: daily`, `architecture-review`, `planning`, or `custom`, whose `format` gives its agenda sections, followed by Action items), `format` (retro columns: Continue / Stop / Puzzle by default; Start / Stop / Continue; Went well / To improve / Ideas; Liked / Learned / Lacked / Longed for; or custom; other kinds: agenda sections), `facilitator` (fixed, rotating, or announced with where the rotation is posted), `record` (the ceremony's page per occurrence, the board, or none), `actions-posted` (where agreed actions are posted, read at wrap), sources (team channels, the team's library meetings, the team's 1:1s, the user's tracker), `work-signals` (tracker queries: rollover, scope added mid-period, blocked or stuck items, bugs, escapes, reopens; on for retros), `min-window-days`.

## The topic tracker

Each ceremony keeps its own topics in `Work/Cadence/<series>/topics.json`, through `cadence.py topics`:

- A topic is something worth raising (a friction, a win, a process question, a pattern) with a title, detail, suggested column, people, links (tracker items, threads) and a dated history: `raised` (first and each time it comes up again), `discussed`, `deferred`, `followed-up`, `note`.
- It can carry the actions a ceremony agreed (owner, due, open, done, dropped).
- Status: `open`, `actions`, `looks-done` (evidence it's handled), `done`, `dropped`. Only the user closes a topic as done or dropped.
- `topics list` shows first raised, times raised and age, so a recurring friction is visible.
- **Private sources get neutral wording:** a topic from a 1:1, a direct message, a reminder or any private source needs `raise-as` wording that points to no one and reveals no conversation, and is flagged with its source ("from a 1:1: raise in your own words or check with them first"). Standing-group material is refused outright.

## Prep additions

1. **Follow up from earlier occurrences,** oldest first: every open action (owner, which occurrence, evidence it's done, with links), deferred topics, open questions.
2. **Suggested topics,** ranked by how much they'd help: recurring, affects several people, slowing delivery, unresolved after an earlier occurrence, a win worth naming. Each with why now, every source (first raised and each recurrence), the suggested column and a **draft card** ready to paste.
3. **Wins and shout-outs,** with who and why.
4. **Work signals,** briefly; only what the queries showed.
5. **Looks done,** with history and evidence.
6. **Not covered:** missing sources, meetings not summarized, an unwrapped earlier occurrence (offer to wrap it first).

Tracker changes (new topics, `raised` events, follow-ups, looks-done) are proposed in the same reply and applied on approval. For planning, prep fills carry-over, capacity (time off and holidays from Professional Base's working hours, on-call, other commitments) and risks, and flags items that aren't ready.

## Wrap additions

Read the occurrence's summary, its record (cards, discussion, actions) and the posted actions; propose `discussed` events with outcomes, agreed actions with owners and dates, `deferred` events, the earlier actions the review checked, and new topics for cards that weren't reached. Topics the prep suggested that the ceremony didn't reach stay open, and the wrap says so. A task the ceremony left the user is proposed for Follow-up Tracker and linked to the topic.

**Output is private:** chat and the local topic tracker; the user copies cards out. With a local record, the occurrence uses the kind's template.

## Facilitating

When the user is up (or asks), the prep drafts a facilitation outline from the template: the action review, card writing, voting, discussion, agreeing actions, with time boxes and the board link. It's posted to the board, record or channel only on the user's approval, unless a local rule the user set allows it.
