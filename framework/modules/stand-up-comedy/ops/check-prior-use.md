---
name: check-prior-use
kind: module-op
module: stand-up-comedy
load-before: Operation: check-prior-use
commands:
  - {"name": "check-prior-use", "args": "<bit | all-pending>", "description": "Check whether a bit's premise has been done before"}
---

# Operation: check-prior-use

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: check-prior-use <bit | all-pending>`: run the prior-use check above on one bit or on every bit with no current check. Normally triggered by the wrap-up offer and also available directly.

## Reference

- **Prior-use check:** checks whether other comedians have done the same or a very similar joke, to avoid accidental copying. This is the only search that looks at other comedians' material.
  - **What it searches:** the web (special transcripts, clip titles and descriptions, reviews, joke databases), plus a local comparison against the user's own burned bits, so a new bit doesn't restate released material.
  - **Queries are paraphrased.** They use keywords for the premise and angle, **never the bit's full text**, so unreleased material isn't sent to a search service word for word.
  - **Overlap has two levels:** premise overlap (common and usually fine, since many comics have done "airline food") and angle/punchline overlap (the level that matters).
  - **Verdicts:** `clear` / `similar-premise` / `close-match`, logged in the bit's `## Prior-use checks` section with the date, the version checked, the queries used, the sources checked, and the specific close items with links. `close-match` means rewrite before stage time, and the user decides how.
  - **Search class:** an absence search at `exhaustive` (`core/ops/search.md`); the paraphrase rule above holds when it's delegated to a searcher, so the brief carries only the premise and angle keywords, never the bit.
  - **Search scope (v2.0):** general web search. Specific sources may be named later once testing shows what actually turns up matches.
  - **Built-in limit:** most stand-up is never transcribed online, so `clear` always means "nothing similar found in the sources checked," never "original." That wording is used every time.
  - **A check goes stale** when the bit's `current-version` moves past `prior-use-version`. Its verdict then reads as outdated, not current.
