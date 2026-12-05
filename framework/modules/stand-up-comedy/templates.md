---
name: stand-up-comedy-templates
kind: module-reference
module: stand-up-comedy
load-before: creating any Stand-up Comedy page, or scaffolding the module
---

# Stand-up Comedy: page templates

Part of Stand-up Comedy: read `modules/stand-up-comedy/module.md` first.

## Scaffolded pages

Written when the module is enabled, with empty dates in `_Template.md` files:

- `Comedy/Premises/_Template.md`
- `Comedy/Bits/_Template.md`
- `Comedy/Sets/_Template.md`
- `Comedy/Performances/_Template.md`
- `Comedy/Releases/_Template.md`
- `Comedy/Comedy Board.md`
- `Comedy/Comedy Library.base`

- **Page templates:** scaffolded as `Comedy/Premises/_Template.md`, `Comedy/Bits/_Template.md`, `Comedy/Sets/_Template.md`, `Comedy/Performances/_Template.md`, `Comedy/Releases/_Template.md`.
  - **Bit page:**
    ```
    ---
    type: bit
    created:
    updated:
    status: drafting
    premise: "[[<Premise>]]"
    themes: []
    runtime:
    current-version: 1
    sets-up: []
    callback-to: []
    derived-from:
    derived-bits: []
    prior-use: unchecked
    prior-use-checked:
    prior-use-version:
    feedback-version:
    research-checked:
    last-performed:
    stage-count: 0
    recent-scores: []
    tags: [type/bit, status/idea]
    aliases: []
    ---

    # Bit - <Name>

    ## Current
    <!-- v1 · <date> · user's wording only -->
    **Setup:**
    **Punch:**
    **Tags:**
    **Act-outs:**
    **Segue in / out:**

    ## Version history

    ## Research notes

    ## Feedback

    ## Stage history

    ## Prior-use checks
    ```
  - **Premise page:** frontmatter as under Folders; body `## Premise` (user's words), `## Branches` (a list, each item `A — <description> · <status>`, with `→ [[Bit - …]]` once chosen), then any `> [!suggestion]` callout, and `## Research notes`.
  - **Set page:** frontmatter as under Folders; body `## Running order` (numbered embeds), `## Runtime` (a Dataview sum of `runtime` over the linked bits, compared with `target-length`), `## Flags` (written by `build-set`).
  - **Performance page:** frontmatter as under Folders; body `## Running order as performed` (a table: #, bit, version, score), `## Notes`.
  - **Release page:** frontmatter as under Folders; body `## Evidence` (a list: link · what it shows · date checked), `## Burn decisions` (a table: bit, matched version, extent, decision, justification, date).
  - **Bit page, once burned:** a `> [!burned]` callout at the top, plus a `## Burn record` section (release link, matched version, extent, evidence links, the user's justification, decision date) added during the Burn review. It's locked after that.
