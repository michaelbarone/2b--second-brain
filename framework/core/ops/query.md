---
name: query
kind: core-op
load-before: Operation: query
commands:
  - {"name": "query", "args": "<question>", "description": "Answer a question from the vault's Wiki, citing pages, and save real synthesis"}
---

# Operation: query \<question\>

1. Read `Wiki/Index.md` first.
2. Open only the relevant pages.
3. Answer from the wiki with citations.
4. Clearly separate what the wiki knows from what Claude adds from general knowledge.
5. If the synthesis is genuinely valuable — not a quick lookup, an actual synthesis across multiple pages — save it as a new `Wiki/Concepts/` page by default, and say plainly that it was saved. Skip saving only if the user says not to, or if it's a thin one-off answer not worth keeping. Defaulting to save-and-tell exists specifically so a good answer can't quietly disappear once the chat ends — "offer and wait" was tried and lost real answers.
6. Append the query to `Wiki/Log.md`.
