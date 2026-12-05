---
name: remote-sync-check
kind: core-op
load-before: the session-start check; check-for-updates, update-vault, add-use-case, remove-use-case, archive, restore, delete
---

# Remote sync check (git)

A vault under git can be edited on more than one computer, or by the Obsidian Git plugin, so the local copy can fall behind its remote. An agent that edits a stale copy creates conflicts the user then has to untangle. This check catches that before work starts. It's a standing instruction the agent follows because it's written here, not a technical hook.

**When it runs:**
- The first time in a session that the agent does substantive work in the vault, before the work that was asked for. Only once per session; if the user declines to pull, don't ask again that session.
- At the start of `check-for-updates`, `update-vault`, `add-use-case`, `remove-use-case`, `migrate`, `archive`, `restore` and `delete`, since each changes many files. These always fetch, whatever the interval.

**Steps:**
1. **Skip silently** if the vault isn't in a git repo, git isn't installed, `git-check-interval` is `off`, or the current branch has no upstream (`git rev-parse --abbrev-ref @{u}` fails). A local-only repo has nothing to pull.
2. **Fetch if the last fetch is old.** The last fetch time is the modified time of the `FETCH_HEAD` file (find it with `git rev-parse --git-path FETCH_HEAD`). Git updates it on every fetch or pull, whoever ran it, and it's per-computer, which is right because staleness is per-computer. Nothing is stored in the vault for this, so the check never creates a file that would itself conflict between devices. If the file is missing or older than `git-check-interval` (`## Vault config`; default `1 day`), run `git fetch` with credential prompts turned off (environment `GIT_TERMINAL_PROMPT=0` and `GCM_INTERACTIVE=never`) and a timeout of about 30 seconds. Fetching changes no vault files, so it needs no confirmation. If it fails (offline, signed out, remote gone), say so in one line, with the age of the last successful fetch, and carry on with the work.
3. **Compare** against the remote branch as last fetched: `git rev-list --left-right --count HEAD...@{u}` gives commits ahead and behind, and `git status --porcelain` shows uncommitted changes.
4. **Report in one line, only if something needs attention:**
   - **Behind:** "The remote has N commits this copy doesn't (last fetched <date>). Pull before I start?"
   - **Behind and ahead (diverged):** say both counts, and that a plain pull won't work. Offer to explain the options (merge or rebase); never choose one without being asked.
   - **Ahead, or uncommitted changes:** a short reminder that the other computers won't see this work until it's committed and pushed. A reminder only; commit or push only on the user's yes.
   - **Up to date:** say nothing.
5. **Pull only on the user's yes,** with `git pull --ff-only`. If there are uncommitted changes, say so first and offer to commit them; never stash, reset or discard them. If the fast-forward fails, stop and explain rather than retrying another way.
