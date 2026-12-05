---
name: contradiction-handling
kind: core-op
load-before: ingest step 4; resolving a #status/contradiction-open item
---

# Contradiction handling

Two independently-sourced claims sometimes genuinely conflict — not a specificity difference, but mutually exclusive statements about the same fact. This section defines how that gets detected, marked, and resolved, so a contradiction is surfaced explicitly rather than silently smoothed over or left for a reader to stumble on unannounced. Dated reads from serial commentary sources (see Conventions) are excluded: a changed view isn't a contradiction, so only their Methods sections are checked. It extends, rather than replaces, the core Boundary "deprecate and link forward instead of deleting" (below) for the specific case of two sourced claims in tension, not just one page going stale.

**Detection (runs as part of `Operation: ingest` step 4 — ripple through touched Entities/Concepts):** when a new source's claim lands on a page that already has a claim about the same fact, classify it before writing anything:
- No prior claim on this point → append normally, nothing else applies.
- Same claim, corroborating → add provenance only (a second citation), no new marking.
- More specific than the existing claim, not actually contradictory (a **granularity** difference — e.g. "Q3 2026" vs. "2026") → propose refining the existing claim in place, resolved live in conversation with the user during the ingest itself. No flag, no task.
- Mutually exclusive with the existing claim (a **contradictory** conflict — e.g. two different dates for the same event) → classify by stakes. A **substantial** contradiction (the existing claim is cited by a Use Case's "How it works," a Recommendation, or is otherwise load-bearing) is always flagged automatically — no need to ask before flagging it, only before resolving it. A **minor** contradiction (a peripheral/detail-level claim) is surfaced live during the ingest conversation instead and resolved with the user in the moment; it only escalates to the full flagging below if the user asks for that.

**Marking a flagged contradiction:**
- Under `strict` citation-rigor (atomic claim + dual link per sentence), the old claim's sentence gets `> [!warning] Contradiction — see [[S - <New Source>]]` directly beneath it; the new claim's sentence gets a matching back-link to the old one.
- Under `standard`/`light` rigor, where claims aren't reliably anchored at sentence granularity, the same callout attaches at the top of the whole Concept/Entity page instead — a coarser anchor, same mechanic.
- Both sides' Summary/Raw pages get a one-line cross-reference too, so the contradiction is visible from the source level, not only the derived-claim level.
- The page(s) carrying the callout get `#status/contradiction-open` (see Tag taxonomy).
- A card lands on the relevant `Projects/` board's Idea column, with its own task page — `Review contradiction: [[<old page>]] vs [[<new page>]]` — same as any other follow-up item, per the core rule that every follow-up gets a card.

**Resolving a flagged contradiction** (worked out on the task page, never silently):
- **New source of truth:** the old claim's callout becomes a `superseded by [[<new page>]]` note. The old claim is kept in place, never deleted or edited away — same discipline as `Raw/` immutability and the Entity-timeline convention above.
- **Both stand, different contexts:** each claim (old and new) gets a `**Scope:**` line added in place, stating when/where it applies. The warning callouts are removed once the scope lines are in place — the scoping *is* the resolution.
- Either way, the actual reasoning goes on the task page itself, not just the outcome — the same discipline `Decisions.md` (Team/Org Knowledge Base) already applies to its own append-only corrections.
- **On resolution, sweep for stale citations:** search the vault for other pages linking to the affected Concept/Entity page (`Use Cases/`, `Recommendations/`, `Outputs/`, `Projects/` especially) and list any hits on the task page as "may need review" — surfaced, never auto-edited. This is a one-time check run at resolution time, not a standing query.
