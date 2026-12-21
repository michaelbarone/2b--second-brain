---
name: find-open-questions
kind: core-op
load-before: Operation: find-open-questions
commands:
  - {"name": "find-open-questions", "args": "[scope] [focus]", "description": "List open, unclear or conflicting points across the vault or one area"}
---

# Operation: find-open-questions [scope] [focus]

A manually-invoked, vault-internal scan of already-ingested material for open questions, ambiguity, and conflicting information — broader than core contradiction handling (`core/ops/contradiction-handling.md`) (literal same-fact conflicts only, automatic at ingest time) and distinct from `Operation: digest` (external/web-facing; this stays vault-internal). Checks existing `Wiki/Arguments/` (and any in-scope `#status/contradiction-open` items) before raising anything new, so repeat runs don't create duplicates, and reports what's still open from before alongside anything newly found. Every finding cites its source — `Wiki/Arguments/` is where the questions themselves get to be speculative, but their existence must trace back to something actually present (or absent) in the scoped material, never manufactured.

**`scope`** (optional) — explicit page/file name(s), an existing tag, and/or a date cutoff (combinable). Kept simple by design — no hub-page/backlink-following scope. If omitted, propose a default (recently-touched Raw/Wiki activity) and confirm before proceeding — never silently scan the whole vault.

**`focus`** (optional) — a short steering instruction narrowing what kind of questions to look for on this run (e.g. "legal concerns and company liability" on one pass, "day-to-day operations and the first 90 days" on the next, over the same material). Without one, look broadly. Worth re-running with a different `focus` over the same material, and worth noting explicitly when a since-answered question suggests a new one.

1. Resolve `scope`; confirm before defaulting to "recent activity."
2. Build a working list of already-open items from `Wiki/Arguments/` (plus in-scope `#status/contradiction-open` items) — split still-open vs. already-resolved.
3. Read the scoped material for unanswered questions, underspecified claims, and informal inconsistencies (not formal contradictions) — `focus` prioritizes, doesn't exclude; note anything else genuinely notable as out-of-focus.
4. Dedup every candidate against the working list — link/extend an existing `Wiki/Arguments/` page rather than duplicating; genuinely new findings get their own page with a dual-link citation to the source it came from.
5. Report the full result (new / extended / reconfirmed-still-open / out-of-focus-but-notable) before finishing — nothing written silently.
6. Append a dated entry to `Wiki/Log.md` recording what was scoped, what was found/extended/reconfirmed, and any `focus` used — this *is* the "tracked as a dated task" record; no separate task-tracking page type needed.
