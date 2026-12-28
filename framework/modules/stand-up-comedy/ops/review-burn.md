---
name: review-burn
kind: module-op
module: stand-up-comedy
load-before: Operation: review-burn
commands:
  - {"name": "review-burn", "args": "<release | bit>", "description": "Check which bits a release has burned"}
---

# Operation: review-burn

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: review-burn <release | bit>`: run the Burn review above for a release (checking all candidate bits) or for one bit (checking it against known releases). Normally triggered by a release being mentioned and also available directly.

## Reference

- **Burn review (burning is permanent, so the decision is evidence-backed):** triggered whenever a release is mentioned anywhere, whether in `log-set`, in conversation, or by the user directly. Claude never burns a bit on its own. The review:
  1. **Find or create the Release page** and record the original link.
  2. **Gather full context.** Transcribe the release where possible (see Recording transcripts). Search the web as needed for release date, platform, reach, availability and whether it's still publicly up (facts at `confirm`, since they feed the burn decision; `core/ops/search.md`). Record every source in `## Evidence` with a note on what it shows. If the context is still thin, say so and name what's missing rather than presenting a weak basis as solid.
  3. **Surface every potential match.** Offer all candidate bits, not just the obvious ones: any bit whose material appears in the release (found by comparing the transcript against each bit's `## Current` and version history, or from the user's list). Each candidate shows the extent of the match (whole bit / core punchline / only a tag / only the premise), the version that matches, and the evidence for it.
  4. **The user decides per bit:** `burned` or `not burned`, with a short justification in their own words. A partial match (e.g. only one tag was released) can be burned as-is, or handled by creating a derived bit first that carries the unreleased parts forward. The user picks which.
  5. **Record the decision** in the Release page's `## Burn decisions` and in a `## Burn record` section on each burned bit. Each record has the release link, the matched version, the extent of the match, the evidence links, the user's justification, and the decision date. A burn needs at least one evidence link. With none, it's recorded as `user-stated, no evidence link`, and the user is asked whether to proceed or wait for evidence.
  6. **Confirm before locking.** Restate that burning is permanent, then apply the lock.
