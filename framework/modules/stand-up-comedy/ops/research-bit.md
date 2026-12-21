---
name: research-bit
kind: module-op
module: stand-up-comedy
load-before: Operation: research-bit
commands:
  - {"name": "research-bit", "args": "<bit | premise> [facts | experience | reach | fact-check]", "description": "Research a bit or premise's topic"}
---

# Operation: research-bit

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: research-bit <bit | premise> [facts | experience | reach | fact-check]`: run topic research on a bit or premise. It does all four types unless specific ones are named, writes to `## Research notes` and sets `research-checked`. Normally triggered by an accepted offer and also available directly.

## Reference

- **Topic research (context and perspective, not jokes):** outside research that helps the user sharpen, update or widen a bit. Findings go in the bit's (or premise's) `## Research notes` section, each note cited to its source link and dated. A substantial source the user wants kept can go through core `Operation: ingest`. Four types:
  - **Facts and specifics:** real details, numbers and recent developments on the topic that could make a bit sharper or more current.
  - **Shared experience:** how people commonly talk about or complain about the topic (forums, reviews, discussion threads), showing which angles are widely relatable and which are niche.
  - **Audience-reach check:** flags references in the bit that are regional, generational, dated or insider knowledge, with research showing how widely they're known. Each flag notes whether the reference may need a line of setup for a wider audience.
  - **Fact-check:** confirms the factual claims a bit relies on, reporting each as `confirmed`, `outdated` or `wrong`, with sources.
  - **When:** on request, or **offered when Claude spots a clear opening**, such as a factual claim in the bit, a reference that may be dated or niche, or a premise that's thin on specifics. Each opening is offered once, in one line, and never re-offered if declined. Accepted research can run in the background, like the prior-use check.
  - **Guardrails:** research **never produces joke text**. Claude may point out what the research suggests (e.g. "most complaints focus on X, not Y"), and the user writes the joke. **Other comedians' jokes on the topic are never shown or summarized.** If research turns one up, it's logged only as a lead for the prior-use check. Queries are paraphrased, the same rule as the prior-use check.
