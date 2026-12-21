---
name: build-set
kind: module-op
module: stand-up-comedy
load-before: Operation: build-set
commands:
  - {"name": "build-set", "args": "<target-length> [context] [themes]", "description": "Build a set list from working bits"}
---

# Operation: build-set

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

- `Operation: build-set <target-length> [context] [themes]`: (1) gather candidate bits (`working` / `a-material`, or `workshopping` for workshop sets, with the context deciding which) and exclude burned bits; (2) propose an opener and closer from recent scores; (3) order the middle by themes and the callback ordering rules; (4) total the runtime against `target-length` and state the difference; (5) flag broken callbacks, missed callback chances, missing segues, and any bit whose prior-use verdict is `close-match` or stale; (6) write the Set page as embeds. It proposes; the user decides the final order.
