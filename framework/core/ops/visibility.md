---
name: visibility
kind: core-op
load-before: writing anything another person will see from vault material (an output for an audience, a message draft, a shared-document edit, an export); creating or relabelling a page with a visibility field
---

# Visibility

Material carries a **visibility** that says who it may reach. Every output meant for someone other than the user has an **audience**, and material goes into it only when its visibility allows. The rule is declared and checked by a script, not left to judgment.

## Labels

| Label | Who may see it |
|---|---|
| `private` | The user only |
| `contained:<id>` | Members of one standing group |
| `shared:<id>` | The user and the people of one context: a 1:1 pair, a project, a team |
| `org` | Anyone in the organization |

`<id>` is a context in the source registry's `contexts` (see `core/ops/sources.md`). A label is recorded as `visibility:` in a page's frontmatter, on a source registry entry, or on a module's own record (a meeting series, a tracker item). An audience can also be `public` (anyone at all, such as a public export); `public` is never a label on material.

## Where material may go

| Audience | Allowed material |
|---|---|
| `private` (chat with the user, a private briefing) | Everything |
| `contained:<id>` | `contained:<id>` and `org` |
| `shared:<id>` | `shared:<id>` and `org` |
| `org` | `org` only |
| `public` | No labelled material |

A module may narrow this for one of its outputs, never widen it.

- **A page without a visibility counts as `private`** wherever a check runs. Only outputs that declare an audience check; nothing that existed before visibility was added starts checking (query answers in chat are private; `draft` and Outputs pages have no audience; `archive` moves pages within the vault).
- **Crossing only through the user.** Material moves to a wider audience only when the user rewrites it for that audience, approves a specific item for it (a private "raise" item, a recommendation summarized for someone else), or relabels the page. Never on the agent's own judgment, and never by paraphrasing what the rule holds back.
- **Held-back material stays unnamed.** An output never mentions a held-back page or what it says; a report may count what was held back.

## Inheritance

A page drawn from one source takes that source's visibility. A page drawn from several takes their combination:

1. Leave out `org`.
2. If one label is left, that's the page's label; if none, `org`.
3. If different labels are left, `private`.

So a summary of a group meeting and a public announcement is `contained:<group>`, while one that mixes two different groups' material is `private`. The user can relabel any page.

## Filter before drafting

Before drafting for an audience, list the candidate pages and filter them:

```
python -E -P _2b/framework/core/scripts/visibility.py allowed --audience <label> --vault <vault root> <page paths...>
python -E -P _2b/framework/core/scripts/visibility.py allowed --audience <label> --vault <vault root> --stdin   (one path per line)
```

It returns `allowed` (paths) and `held-back` (paths and the reason, never content). Read only the allowed pages for that output. `combine <labels...>` gives a new page's label; `check <label> --vault <vault root>` checks a label is valid and its context exists. `--keep-unlabelled` passes pages without a label through to the caller's own rules (Vault Publishing uses it). Without Python, read each page's `visibility` and apply the tables above yourself, saying that the script wasn't available.
