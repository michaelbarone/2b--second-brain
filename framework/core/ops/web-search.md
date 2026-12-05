---
name: web-search
kind: core-op
load-before: any web search
---

# Web search

Every web search follows these rules, whether a core operation, a module operation or the user in conversation asks for it. They set how hard to look before saying nothing was found. One empty search is not evidence that nothing exists. But searching on after the answer turns up, or after new queries stop finding anything new, wastes the user's time and usage. A module's own search rules (for example Stand-up Comedy's paraphrased queries, or Projections never searching mid-build) still apply on top of these.

**Check the vault first.** Before searching the web, look in `Raw/`, `Inbox/` shortlists and Summaries. A link the user has already given counts as the first result.

**Two kinds of search:**
- **Lookup:** a specific fact that almost certainly exists somewhere, such as a date, a price, a release or an official page. Stop at the first credible source that answers it. When the fact carries weight (an Outputs claim, a verdict, a score's input, a requirement's basis), also find a second, independent source.
- **Sweep:** a search where "nothing found" is a possible answer that someone will rely on. Examples are whether something has been done before (a prior-use check), red flags, competitors or alternatives, and where a release appeared. A sweep needs more effort before reporting nothing.

**Before reporting "nothing found":**
1. **Vary the query instead of repeating it.** Try at least 3 different queries for a lookup and 5 for a sweep. Each one must change something real:
   - alternate names (a former product name, a full name, an abbreviation spelled out, other spellings);
   - broader or narrower wording;
   - the exact phrase in quotes, and then without quotes;
   - the likely kind of source (`site:` a known platform, forum, database or transcript site);
   - the date range, when recency matters.
   Reordering words doesn't count. If a long, specific query returns nothing, shorten it first.
2. **Read past the snippets.** Open the one or two most promising results even when the snippet shows no match, because the answer is often in the page body. A near miss (right topic, wrong detail) is a lead for the next query, not a dead end.
3. **Use the thorough mode once.** If the search tool has a more thorough or extended mode, use it for the last attempt instead of running more ordinary queries.
4. Run independent queries in parallel where the tool allows it.

`digest` needs only 2 queries per topic, since a quiet day is common.

**When to stop:**
- **Found:** a lookup stops at its answer, without extra searching just to add citations. In a sweep, a match ends that line of search, but the other lines still run when the operation needs every match (for example, a Burn review's candidates).
- **Saturation:** once the minimum is met, stop when two queries in a row return only results already seen, or nothing relevant.
- **Cap:** stop after about 6 queries for a lookup or 12 for a sweep, report what was found, and ask before searching further.

**Reporting a negative result:** say "nothing found", followed by what was checked:
- how many queries ran, and what they were (a short list);
- which pages were opened;
- what couldn't be checked, such as paywalled pages, failed fetches, or material that usually isn't online.

Never word it as "doesn't exist" or "there are none". Then offer one next step in one line: a named source to try, or a link the user may have. When the operation keeps a log of its searches (for example a prior-use check's queries), the same details go there.

**A failed fetch isn't an empty result.** If a page times out, blocks automated access or comes back empty, retry it once (with another fetch tool, if one is available). If it still fails, report it as "couldn't check", never as "nothing there".

**When the user asks to keep searching,** try angles not yet covered instead of rerunning earlier queries, and report what was covered the same way.

**When the user supplies a link the search missed,** read it and use it. Say in one line which kind of query would probably have found it, for example a missing alternate name or a source type that wasn't tried. If the miss shows a source this kind of search should always include, offer to add that source to the operation's notes in the vault's `2b-instructions.md`, and add it only on a yes.
