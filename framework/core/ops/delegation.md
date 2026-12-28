---
name: delegation
kind: core-op
load-before: an operation step that says to delegate, or a search `core/ops/search.md` says to delegate; editing a delegation agent file (.claude/agents/2b-*.md, .codex/agents/2b_*.toml)
---

# Delegation to a subagent

Some operation steps are bulk work: reading a long source and writing pages from it, where the judgment needed is narrow and the text read is large. An operation that marks a step **delegable** hands that step to a subagent running a smaller model at lower reasoning effort, when the agent tool supports it. This saves usage in two ways: the smaller model costs less per token, and the long text never enters the main session's context, so it isn't sent again on every later turn.

Delegation never changes what is done, only who does it. The subagent follows the same framework files and boundaries as the main session. Where delegation isn't available, the main session does the step itself.

## Roles

Each delegable step names a **role**. A role has its own agent file per agent tool, so each role can use its own model and effort. Roles are not shared between steps of different kinds just to save a file: a role is shared only where the work, and so the right model, is the same.

| Role | Used by | Claude Code | Codex |
|---|---|---|---|
| ingester | `ingest` steps 3-6 for a video source; `check-watchlist` (through `ingest`) | `.claude/agents/2b-ingester.md` | `.codex/agents/2b_ingester.toml` |
| searcher | a search at `confirm` or `exhaustive`, or several independent searches, from any operation or conversation (`core/ops/search.md`, Delegating a search) | `.claude/agents/2b-searcher.md` | `.codex/agents/2b_searcher.toml` |

The agent files are standard files (see `core/ops/standard-files.md`, Apply `instructions`): the framework owns each file's name, description and instructions, and the vault owns its model and effort. Other agent tools get agent files as they are tested. Until then they take the inline path below.

## How to delegate

1. **Check the role is available:** the agent tool can start a subagent, and the role's agent file for that tool exists in the vault. Use the role by its name for that tool (Claude Code `2b-ingester`, Codex `2b_ingester`), asking for it explicitly: "use the 2b-ingester subagent".
2. **Hand over a work packet:** the operation, the step numbers, and the inputs by file path (never paste a long text into the hand-off). For the searcher, the packet is the search brief (`core/ops/search.md`). Add any decision the user made in this session that bears on the step, since the subagent doesn't see the conversation.
3. **The subagent returns a short report,** not the pages it wrote. The searcher returns the search report (`core/ops/search.md`, The report) instead of the list below. Other roles return:
   - pages created and pages changed, by name
   - contradictions found and how each was classified (see `core/ops/contradiction-handling.md`)
   - claims marked `unverified`, and caption errors that matter
   - anything the vault's own rules ask an ingest or other operation to report (e.g. a `## Vault extensions (local)` line asking what a source changes), as a few lines at most
   - anything it couldn't do, and why
4. **The main session finishes the operation:** the steps the operation keeps for itself (for `ingest`, `Wiki/Index.md` and `Wiki/Log.md`), reviews the report, and tells the user. It doesn't re-read the pages the subagent wrote unless the report flags a problem or the user asks.
5. **One subagent at a time** when several items are processed (e.g. a watchlist run): subagents running at once would edit the same Entity and Concept pages. The main session updates shared index pages once, after the last one. Searchers are the exception: they never write to the vault, so independent searches may run at once.

## When delegation isn't available

- **Inline:** if the tool has no subagents, they're turned off, or the role has no agent file for this tool, the main session does the step itself, following the same files. Nothing else changes.
- **Say so once:** the first time in a session a delegable step runs inline in a tool listed in the Roles table, say in one line that the role's agent file is missing and that adding it (an update offers it, as a standard file) would make the step cheaper. Don't repeat it that session.
- **Another tool:** for an agent tool not in the Roles table, run inline without comment.
- **By hand, in any tool:** a user can run a batch of delegable work in a separate session switched to a smaller model. That works with no agent files at all.

## Agent file contents

Every agent file says the same thing in its own tool's format:

- **Who it is:** the 2b `<role>` for this vault.
- **What to read first:** `2b-instructions.md`, in full, and then what it says to load for the steps it was given: the operation file, the hook file of every enabled module that hooks that operation, and the matching vault extensions and memories.
- **What to do:** only the steps named in the work packet, on the inputs named.
- **What to return:** the report in "How to delegate".
- **Model and effort:** a smaller model and low effort to start; the searcher starts at medium effort, since telling candidates apart is the judgment it's there for. The vault may change them; updates keep the vault's choice.
