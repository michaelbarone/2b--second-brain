---
name: review-prep
kind: module-op
module: people-management
load-before: Operation: review-prep
commands:
  - {"name": "review-prep", "args": "<person> [--promotion]", "description": "Prepare for a performance review or promotion: what's on record, by rubric area; never a rating"}
---

# Operation: review-prep \<person\> \[--promotion\]

Part of People Management: read `modules/people-management/module.md` first.

The framework doesn't do performance reviews. This gathers what the user needs to write one, or to build a promotion case, for a report or for themself.

1. **The rubric:** when `references.rubric` (and `references.ladder`) are registered, read them live and cite them; otherwise the configured `rubric`; otherwise the fallback, and say so. The person's level is their page's `level` (ask if missing); the next level comes from the rubric's `levels`.
2. **Gather from what's on record** for the period (default: the `summary-period` start): `people_mgmt.py review-prep --person <page> [--since D]` gives the areas, goals and how they moved, cadence, flags and notes, and lists what else to read (the library's meetings with the person, their tracker items, the 1:1 record's goal blocks).
3. **Place each item** under an area as `{area, text, source, citation, date, kind: outcome | level, counter, as-written}` and run `review-prep ... --items <file>`. It refuses activity counts, response times, presence and comparisons between people, and anything without a source, citation and date, and marks areas with nothing found.
4. **Show** per area: the expectations at the current level (and the next, with `--promotion`), the evidence, counter evidence, "nothing on record" where that's so, and earlier coaching notes on thin areas. Then goals and how they moved, cadence and gaps, flags and open follow-ups.
5. **Never** a rating, a readiness call, an average across areas or review text; the 1-5 meanings in the rubric describe evidence for the user's own judgment. Saved privately only on request.
