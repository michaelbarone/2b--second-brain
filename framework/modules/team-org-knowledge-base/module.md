---
name: team-org-knowledge-base
title: Team / Org Knowledge Base
version: 4.3
kind: standalone
requires: []
folders: [People/]
operations: [compare-sop-to-source]
load-before:
  paths: [People/, Decisions.md]
hooks:
  review: module.md
  archive: module.md
always:
  - "`Decisions.md` entries are never edited; a correction is a new dated entry that supersedes the old one, linked forward."
scaffold: [Decisions.md, People/_Template.md]
commands:
  - {"name": "compare-sop-to-source", "args": "<SOP page> <new source>", "description": "Compare new material against an SOP page and report what needs to change"}
---

# Team / Org Knowledge Base

**Module version: 4.3**

**Use case:** internal documentation, onboarding, and institutional decision history for a team or organization.

- **Folders:** `People/` — one page per team member/role (distinct from `Wiki/Entities/`, which stays for external companies/products/people).
- **New pages** (templates in `modules/team-org-knowledge-base/templates.md`): `Decisions.md` — append-only decision log: what was decided, when, by whom, and why (the rationale, not just the outcome).
- **Document authority tiers:** every page in this module carries an `authority` field ranking it: `source-of-truth` (leadership-approved, effectively read-only — e.g. `Decisions.md` entries), `core` (technical/foundational, stable), `working` (sprint notes, meeting notes, subject to revision), or `archive` (outdated, retained not deleted). When two documents conflict, the higher tier wins by default — Claude flags the conflict explicitly rather than silently picking one, but the tier gives a starting precedence rule multi-person teams need and a single-curator vault doesn't.
- **Tags:** `#type/person`, `#type/decision`.
- **Onboarding pattern:** a page per role/team, split into three phases — **learning/integration** (standing context, links into the relevant Concepts and People pages rather than duplicating information), **contribution/collaboration**, and **autonomy/growth**. Buddy/mentor support is named as a distinct mechanism from manager check-ins.
- **Content-origin convention:** any note copied from an AI conversation gets a `contains-AI` tag; a folder-routing automation (e.g. Auto Note Mover) files tagged notes into a dedicated subfolder, separating human-authored from agent-generated content by mechanism rather than by habit alone.
- **SOP review cadence:** a `core`-tier page gets reviewed annually by default; `source-of-truth` pages less often; `working` pages have no formal cadence; `archive` pages are never reviewed. Each review bumps a lightweight version — minor edits increment the decimal (v1.1), structural changes increment the whole number (v2.0) — noted directly on the page.
- **Ecosystem tie-in:** tooling/process inventory that's org-wide (not personal) lives in the core `Ecosystem.md`, tagged by owning team if useful.
- **Operations:**
  - `Operation: compare-sop-to-source <SOP page> <new source>` — compares newly-ingested material against the named SOP page and reports exactly what needs to change.
- **Boundaries addition:** decisions are never edited after logging — corrections get a new dated entry that supersedes the old one, linked forward.
- **Archive behavior:** archiving a page with `authority: source-of-truth` gets an extra warning in the `Operation: archive` preview, naming the page and its tier, before the user confirms. `Decisions.md` is append-only: it's never archived and never given link markers, so its links to archived or deleted pages stay as they are, like `Wiki/Log.md`'s.
- **Recommended plugins:** Bases/Dataview (query `Decisions.md` and `People/` by `authority`, owning team, or status), Auto Note Mover (routes `contains-AI`-tagged notes automatically), a web clipper (importing externally-sourced material into `Raw/`).
- **Migration note (from 3.x to 4.0):** `Operation: check-workflow-currency` is now `Operation: compare-sop-to-source`, with the same arguments and behavior. Offer to update any mention of the old name in the vault's own pages (e.g. `2b-instructions.md` or SOP pages); leave log entries as they are.
