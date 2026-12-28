---
name: digest
kind: core-op
load-before: Operation: digest
commands:
  - {"name": "digest", "args": "", "description": "Gather web news on this vault's digest topics into Inbox"}
---

# Operation: digest

1. Search the web for the most significant news in the vault's `digest-topics` (`## Vault config`; if not set, ask the user what to scan for and offer to save it with `Operation: config`) from the last 24 hours (or since the last digest, whichever is longer). This is an enumerate at `quick`, 2 queries per topic (`core/ops/search.md`).
2. Write `Inbox/Digest <DATE>.md` with 5-8 items, each with a one-line summary and likely wikilinks.
3. Flag items with high topic velocity (multiple independent sources covering the same thing in a short window) as candidates worth a closer look.
4. Add a card linking the new digest file to `Projects/Board.md`'s Idea column (see core Conventions) so it's visible in the follow-up tracker, not just discoverable by browsing `Inbox/`.
5. Run the deadline sweep (step 1 of `review`) as part of this operation.
6. Do not auto-ingest. The user chooses what enters the wiki.
