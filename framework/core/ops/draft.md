---
name: draft
kind: core-op
load-before: Operation: draft
commands:
  - {"name": "draft", "args": "<Outputs page> <topic(s)>", "description": "Stitch cited claims from the Wiki into a first draft on an Outputs page"}
---

# Operation: draft \<Outputs page\> \<topic(s)\>

The "harvest" step — stitching cultivated Arguments/Concepts claims into a first-pass deliverable, the way atomic claims act as jigsaw pieces for a manuscript.

1. Gather the atomic claims already captured across the relevant `Wiki/Concepts/` and `Wiki/Arguments/` pages for the given topic(s).
2. **If the target Outputs page falls under a flavor module that declares an `**Output template:**`** (see the module's `module.md`; the skeleton itself is its Outputs `_Template.md` in `templates.md` — e.g. Academic Paper's paper/thesis skeleton, Competitive Intelligence's comparison-matrix skeleton, Product Discovery/Decision-Making's decision-memo skeleton), fill that specific template's shape rather than a generic page. Otherwise stitch into a plain first-draft page.
3. Stitch the gathered claims into the draft using embeds (`![[Note]]`) or inline text, preserving every claim's existing citation — nothing gets re-derived or re-stated without its link.
4. Flag gaps explicitly: any point the draft needs that isn't yet backed by a Concepts claim is listed as "needs a source," never invented to fill the gap.
5. This produces a first pass for the user to edit, not a final deliverable — it does not get treated as approved or published on its own.
