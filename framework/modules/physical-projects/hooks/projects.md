---
name: physical-projects-projects
kind: module-reference
module: physical-projects
load-before: Operation: plan-project, check-project, close-project, log-cost or log-work on a physical project
---

# Physical Projects: Projects extension

Part of Physical Projects: read `modules/physical-projects/module.md` first.

- **Projects extension:** applies to projects with a `profile` field from this module; `plan-project` asks "is this a physical project?" when it can't tell.
  - **Fields** added to the project page (core `type: project`): `profile` (link), `property` (link or list), `level` (the profile's level or goal, e.g. driver / show / concours, cosmetic / full gut), `who-does` (`diy` / `hire` / `hybrid`, the overall approach; per-phase choices live in the milestones), `jurisdiction` (city or county, state or region, country; only what local checks need), `anchor-date` (countdown profiles, see Countdown projects).
  - **Sections** added to the project page, each only when used: `## Local checks`, `## Materials` and/or `## Parts`, `## Bids`, `## Decisions`. A long materials list or parts inventory can move to its own page beside the project page (`<project> - Materials.md`, `<project> - Parts.md`).
  - **`plan-project` adds:** which property (offering `add-property` if new), which profile, the level, the overall DIY / hire / hybrid approach, and the anchor date for a countdown profile; copies the profile's phases, gates and dependencies as milestones, using core's conventions; seeds the profile's local checks as research milestones and its lead-time items as dated tasks; offers a materials list or parts inventory. Core's own steps (budget, a board of the project's own for a big job) run as usual.
  - **`check-project` adds:** lead-time items not yet ordered or booked; materials needed by an upcoming milestone and not received; due dates outside their condition or season window; local checks missing, unsourced or over about a year old; payment lines coming due and whether their milestone is done; bids about to expire.
  - **`close-project` adds:** the hand-off to the property page (see Close-out and hand-off).
  - **`log-cost` adds:** a cost matching a materials-list item updates that item's status (`ordered` for committed, received or installed as the user says).
  - **`log-work` adds:** photo links and, for teardown work, parts-inventory updates.

- **Close-out and hand-off:** core's punch list and close-out note, plus: specs, finishes and materials used go to the property page's Specs; warranties and manuals to its documents with expiry lines; maintenance (establishment watering, service intervals, re-finishing) to recurring tasks on the property page; a log entry on the property page linking the project; any obligation that outlasts the project (lien or claim windows, a held-back payment, a final inspection or registration) stays as a dated line.
