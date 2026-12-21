---
name: dashboard
kind: core-op
load-before: Operation: dashboard; editing Dashboard.md or a Bases/Dataview view
commands:
  - {"name": "dashboard", "args": "", "description": "Build or refresh Dashboard.md"}
---

# Dashboard and Operation: dashboard

## Dashboard

`Dashboard.md` is an **optional** core page — not part of every vault's mandatory scaffold, but any vault can have one, built and refreshed by `Operation: dashboard` (below) from two widget sources:

- **Core widgets** — exist regardless of which modules are active: total `Wiki/Concepts/` count, recent `Wiki/Log.md` activity, **Resurfaced items** (below), and **needs attention** — upcoming-due/overdue Milestones, stale projects (paused ones excluded until their `resume-date`), projects whose budget forecast exceeds budget plus contingency, and cards carrying a `#status/blocked` or `#status/waiting-on-answer` tag (see the card-state tags in `core/ops/projects.md`), across every `Projects/` board, all carrying a Board column so a row's board is visible without opening the page when more than one board is active. Defined once here, not per module.
- **Module-specific widgets** — each module/flavor *may* declare a `**Dashboard contribution:**` line in its `module.md` (parallel to `**Output template:**`, equally optional) describing what of its own assets is worth surfacing and how. Not every module needs one — a module with nothing dashboard-worthy simply omits the line, same as a module with no extra Boundaries omits that line.

**Rendering:** every widget query excludes `_2b/` and `Archived/` (e.g. `path does not include _2b/` in a Tasks query, `-"_2b"` in a Dataview source), since those plugins index folders Obsidian's own search excludes. Widgets are Bases/Dataview query embeds wherever the underlying data supports live filtering (counts, "due soon," recent activity) — consistent with the existing Dynamic views convention, so the dashboard self-maintains as long as frontmatter/checklist metadata stays accurate rather than needing manual regeneration. A widget that genuinely can't be expressed as a live query (rare) falls back to something `Operation: dashboard` recomputes on request.

**Resurfaced items (core widget):** a small, deterministic daily rotation surfacing old, easy-to-forget material — specifically `Wiki/Arguments/` pages with no recent update (speculative ideas that went cold) and `Inbox/` items awaiting a decision that never got made. Deterministic by design (seeded by the day's date, e.g. via a DataviewJS selection keyed on `dayOfYear % candidateCount`) so it rotates on its own without a scheduler and shows the same picks all day rather than reshuffling on every reload. Starts minimal — these two sources only, not every core folder — and is meant to expand only once it earns its keep, not speculatively. This is the core-level analogue of a module's own `**Dashboard contribution:**` line, just not tied to any one module since both source folders exist in every vault regardless of active modules.

**Not a replacement for `Wiki/Index.md`** — Index is the hand-maintained catalog of every page; Dashboard is a live, narrower "what needs attention right now" view assembled from active modules' own declared contributions.

## Dynamic views (Bases / Dataview)

`Wiki/Index.md` is the hand-maintained table of contents — good for "what pages exist," bad for "show me everything tagged `#status/active`" or "sort every source by year." For anything better expressed as a live filtered list than a manually updated one, set up a property-driven view instead, using Obsidian's built-in Bases feature (or the Dataview community plugin on older Obsidian versions — note whichever is in use in `Ecosystem.md`):

- Filter by folder or `type` (e.g. everything where `folder is Raw`).
- Sort/filter by any frontmatter property (`year`, `rating`, `status`, `target-date`).
- Worth setting up in nearly every vault regardless of active module: a reading/backlog list, an "active" list, and a chronological archive.

These views self-maintain as long as frontmatter stays accurate — they are not something Claude regenerates by hand, only something Claude keeps the underlying properties correct for.

## Operation: dashboard

Builds or refreshes `Dashboard.md` (see Dashboard above). Safe to run any time — assembling is idempotent, always reflecting current state rather than accumulating stale content.

1. If `Dashboard.md` doesn't exist yet, ask before creating it (same as any new top-level page) — this operation never runs unprompted.
2. Gather the core widgets (total `Wiki/Concepts/` count, recent `Wiki/Log.md` activity, Resurfaced items, needs attention) — always included.
3. For each currently active module/flavor, check its `module.md` for a `**Dashboard contribution:**` line. Skip modules that don't declare one — that's expected, not an error.
4. Render each included widget as a Bases/Dataview query embed where the module's contribution spec supports it (the default); fall back to computed static content only where a widget genuinely can't be expressed as a live query.
5. Include a short orienting-context excerpt (echoing this vault's own Purpose/tone) and, if a terminal-style plugin is installed (check `.obsidian/community-plugins.json` the same way plugin-presence is checked elsewhere), a one-line note on how to open it alongside this page — Claude cannot install the plugin itself, only detect and point to it.
6. Write/overwrite `Dashboard.md` with the assembled result. Append to `Wiki/Log.md`.
