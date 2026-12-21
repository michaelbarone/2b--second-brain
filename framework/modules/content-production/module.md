---
name: content-production
title: Content Production
version: 4.3
kind: standalone
requires: []
folders: [Content/, Sponsors/, Armory/, External Sources/]
operations: [new-topic, prep-piece, update-sponsor, analyze-performance]
load-before:
  paths: [Content/, Sponsors/, Armory/, External Sources/]
hooks:
  ingest: module.md
  check-watchlist: module.md
  lint: module.md
  archive: module.md
always: []
scaffold: [Content/Content Board.md, Content/_Template.md, Sponsors/_Template.md, External Sources/_Template.md]
commands:
  - {"name": "new-topic", "args": "<topic>", "description": "Check a new content topic for continuity and sourcing, and add an Idea card"}
  - {"name": "prep-piece", "args": "<topic or Content page>", "description": "Prepare a piece: packaging, hooks, verified-fact cheat sheet and key dates"}
  - {"name": "update-sponsor", "args": "<sponsor>", "description": "Update a sponsor's requirements, dates, assets and approval status"}
  - {"name": "analyze-performance", "args": "", "description": "Ingest performance data and update the playbook with receipt-backed rules"}
---

# Content Production

**Module version: 4.3**

**Use case:** a recurring content pipeline — video, writing, podcast, or other periodic output, potentially with external creators to track and sponsors to manage. (Generalized from a working YouTube-channel vault.)

- **Folders:**
  - `Content/` — one page per piece of content (frontmatter: `type: content`, `status`, `target-date`, `sponsor` if any).
  - `Sponsors/` — one page per sponsor: contacts, deliverables, required assets, due dates, approval status, and a structured **contract terms** section covering seven named categories (deliverables, deadlines/revisions, payment terms, content ownership/usage rights, exclusivity, confidentiality, termination grounds).
  - `Armory/` — tools and technical builds supporting production (not content ideas themselves — link the two if a build becomes the subject of a piece).
  - `External Sources/` — immutable pages for other creators'/competitors' content, one per item, named `EXT - <Creator> - <Title>.md`. Treated like `Raw/` (never edited after creation).
- **New pages** (templates in `modules/content-production/templates.md`): `Content/Content Board.md` — Kanban board, columns `Idea → On Deck → Research → Scripting/Drafting → Produced → Packaging → Published`. Named `Content Board`, not `Board`, so it never clashes with the core `Projects/Board.md` (see core Conventions: page names are unique across the vault).
- **Migration note (from 3.x to 4.0):** the board used to be `Content/Board.md`, which has the same page name as the core `Projects/Board.md`, so a plain `[[Board]]` link could point at either. Rename it to `Content/Content Board.md`. Renaming inside Obsidian updates links automatically; otherwise update them in the same pass. Check each existing `[[Board]]` link and point it at the board it actually meant, asking the user where that isn't clear. If the vault already worked around the clash with an alias such as `Content Board`, keep it, since it now matches the filename.
- **Tags:** `#type/content`, `#type/sponsor`, `#type/creator`.
- **Entity convention:** the vault's own producer gets a self-node Entity page linking every piece of content, covered topics, and performance metrics. Other creators/competitors get their own Entity pages, linked from their items in `External Sources/`.
- **Concepts convention:** track topic velocity (multiple sources hitting the same topic in a short window) and format velocity (which formats the algorithm/market currently favors) on creator/topic pages, marked unverified unless backed by concrete metrics.
- **Operations:**
  - `Operation: new-topic <topic>` — continuity check against the self-node's covered-topics list, create an Idea card, assess whether the wiki has enough supporting sources (flag `under-resourced` if not), offer a sourcing shortlist rather than auto-ingesting, and check the idea against upcoming key dates (holidays, industry events, campaigns).
  - `Operation: prep-piece <topic or Content page>` — continuity check, suggested packaging/hooks, topic velocity read, a cheat sheet of verified facts, a key-dates check, move the piece to Research/Scripting.
  - `Operation: update-sponsor <sponsor>` — update requirements/due dates/assets/approval status, sync linked Content pages and the board, run the deadline sweep.
  - `Operation: analyze-performance` — ingest performance data, compare against past output and comparable output from other creators, update the relevant Outputs playbook with receipt-backed rules.
- **Boundaries addition:** never mark a sponsor deliverable approved without the user's confirmation; never move a card to Produced or Published without the user confirming it happened in reality; never let the Idea/On Deck columns grow past what production capacity can realistically absorb — an overloaded early-stage column gets flagged as a signal to stop pulling in new ideas, not silently accumulated.
- **Note:** a "beat" is this module's application of the core deep-citation convention — the pinpoint location is a timestamp instead of a PDF highlight or block reference. Any lint check for missing pinpoint citations applies to beats too.
- **Independence:** `Content/Content Board.md` is this module's own file, kept separate from the core `Projects/Board.md` and from any other active module's board. Stacking modules never merges or overwrites either — each use case keeps its own file, always.
- **Archive behavior:** `Operation: archive` never trims the self-node's covered-topics list. An archived topic's entry stays, with its link marked `*(archived)*`, and becomes plain text with a `(deleted <date>)` note if the archive is later deleted, so `new-topic` and `prep-piece` continuity checks still see that the topic was covered. `External Sources/` pages follow the same archive rules as `Raw/`: moved and deleted only through the archive operations, never edited.
- **Recommended plugins:** Kanban (for `Content/Content Board.md`), Bases/Dataview (filter Content by status/target-date), a web clipper (importing `External Sources/` items).
