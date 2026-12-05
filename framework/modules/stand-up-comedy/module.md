---
name: stand-up-comedy
title: Stand-up Comedy
version: 5.2
kind: standalone
requires: []
folders: [Comedy/]
operations: [develop-bit, feedback-bit, research-bit, check-prior-use, build-set, log-set, review-burn, review-material]
load-before:
  paths: [Comedy/]
hooks:
  ingest: module.md
  review: module.md
  plan-day: module.md
  dashboard: module.md
  archive: module.md
always:
  - "Never write into the user's joke wording; suggestions and feedback go in callouts."
  - "Never send a bit's full text to a search service."
  - "Never mark a bit burned without a Burn review and the user's per-bit decision, and never edit a burned bit."
scaffold: [Comedy/Premises/_Template.md, Comedy/Bits/_Template.md, Comedy/Sets/_Template.md, Comedy/Performances/_Template.md, Comedy/Releases/_Template.md, Comedy/Comedy Board.md, Comedy/Comedy Library.base]
---

# Stand-up Comedy

**Module version: 5.2**

**Use case:** developing your own stand-up material, from idea → premise → branches → bit → (chunk) → set, with performance feedback flowing back into the bits. All joke content is the user's. Claude structures, links, times, checks, researches, gives feedback and suggests, but never writes into the user's wording.

- **Folders:**
  - `Inbox/`: raw ideas, as core quick captures. Frontmatter `type: idea`. Voice-memo transcripts land here too. No structure required: capture fast.
  - `Comedy/Premises/`: one page per premise (a topic plus an attitude, e.g. "X is weird/scary/stupid because…"). Frontmatter: `type: premise`, `status` (`exploring` / `developed` / `parked`), `from-idea` (link to the Inbox capture), `themes` (list). Holds the premise statement in the user's words and a `## Branches` section (see Branching).
  - `Comedy/Bits/`: one page per bit, the core working unit. Frontmatter: `type: bit`, `status` (see Bit lifecycle), `premise` (link), `themes`, `runtime` (estimated minutes, e.g. `1.5`), `current-version` (integer), `sets-up` (list of bits this plants something for), `callback-to` (list of bits this pays off), `derived-from` (link, when grown from a burned or retired bit), `derived-bits` (list, the reverse link), `prior-use` (`unchecked` / `clear` / `similar-premise` / `close-match`), `prior-use-checked` (date), `prior-use-version` (the `current-version` that check covered), `feedback-version` (the `current-version` last given craft feedback, empty if never), `research-checked` (date of the last topic research, empty if never), `last-performed` (date), `stage-count`, `recent-scores` (list, newest first, last 5), `burned-in` (link to its Release page) + `burned-date` (only when burned), `locked` (`true` only when burned).
  - `Comedy/Chunks/` (optional): a themed run of bits always performed together in a fixed order with fixed segues, used as a single unit in sets. Frontmatter: `type: chunk`, `bits` (ordered list), `runtime` (sum), `themes`. The body embeds each bit in order, with the chunk's own segue lines between them, so segues live in one place. The folder is created at setup but not required: useful once there's 10+ minutes of material, and until then sets reference bits directly. **Using part of a chunk:** a set may use a whole chunk (embedded as one unit) or only some of its bits. When it uses only some, the set embeds those bits individually, and `build-set` flags that the chunk's segues and internal callbacks no longer apply, so they can be checked. The chunk page itself is unchanged.
  - `Comedy/Sets/`: one page per reusable set. Frontmatter: `type: set`, `target-length` (minutes), `context` (e.g. open mic, showcase, feature, headline), `status` (`draft` / `active` / `archived`). The body is an ordered list of embeds, `![[Bit - Name#Current]]`, so reading the set page gives the full script. Editing a bit updates every set that uses it, and set pages never hold their own copy of bit text.
  - `Comedy/Performances/`: one page per show. **Never edited after creation, same as `Raw/`.** The one exception is filling an empty `transcript` field once a transcript arrives later. Frontmatter: `type: performance`, `date`, `venue` (link to its Entity), `set` (link), `recording` (original link, optional), `transcript` (link to its Raw transcript, optional). The body snapshots the running order as performed, with each bit's version number at the time. Set pages keep changing, so the performance page is the only accurate record of what was actually done that night. It also holds one score per bit and the user's notes.
  - `Comedy/Releases/`: one page per public release of material, whether recorded or broadcast (a special, album, TV/streaming spot, podcast appearance, social clip, anything else). It's the evidence record behind any burn decision. Frontmatter: `type: release`, `kind` (free text, e.g. special / album / tv / podcast / clip), `release-date`, `platform`, `url` (original link), `transcript` (link to its Raw transcript, optional), `availability` (e.g. public / paywalled / taken down, as last checked, with the date), `bits-reviewed` (list), `bits-burned` (list). The body holds `## Evidence` (every link and source used, each with a one-line note on what it shows) and `## Burn decisions` (one entry per bit reviewed; see Burn review).
  - **Recording transcripts:** when a performance or release has a recording, it's transcribed where possible and saved as an immutable `Raw/` source (`R - <date> <venue or release> Transcript.md`, frontmatter `source-type: performance-recording` or `release-recording`, `source-url` set to the **original link**, always kept). How: if the recording is on a video platform, follow the vault's video-ingest transcript steps; if it's a local audio/video file, use a speech-to-text tool if one is available in the session; otherwise ask the user to paste a transcript or skip it. **Never fabricate or reconstruct transcript content.** If it can't be transcribed, only the original link is recorded.
  - Entities: venues, rooms, bookers, and other comics as ordinary Entity pages. If Personal CRM is also active, bookers and comics are CRM contacts instead.
- **New pages:** `Comedy/Comedy Board.md` is a Kanban board for early-stage material, with columns `Idea → Premise → Drafting → Workshopping`. `Comedy/Comedy Library.base` (Bases, or a Dataview table where Bases isn't available) covers stage-tested material, i.e. bits in `working` / `a-material` / `retired` / `burned`, sortable by status, runtime, themes, recent scores, last performed and prior-use verdict. **Board ↔ library hand-off:** a card follows its material from Idea (the Inbox capture) to Premise (the premise page). When a branch is chosen, that bit gets its own card in Drafting. A premise's card is archived once none of its branches is still `exploring`. A bit's card is archived when the bit reaches `working`, and from then on the library table shows it.
- **Migration note (from 4.x to 5.0):** `Comedy/Board.md` and `Comedy/Library.base` are renamed to `Comedy/Comedy Board.md` and `Comedy/Comedy Library.base`. The old names clashed with the core `Projects/Board.md` and with other modules' library views. Rename both; renaming inside Obsidian updates links and embeds. Check each existing `[[Board]]` link and point it at the board it meant, asking the user where that isn't clear.
- **Tags:** `#type/idea`, `#type/premise`, `#type/bit`, `#type/chunk`, `#type/set`, `#type/performance`; `#status/burned` on burned bits (on top of the frontmatter `status`) so they stand out in graph and search.
- **Bit lifecycle:** `drafting → workshopping (tried on stage) → working → a-material`. Any status from `workshopping` onward can go to `retired` or `burned`.
  - **Retired:** set aside by choice (it stopped working, got outgrown, or no longer fits). It can come back at any time to `workshopping` or `working`, reworked or not, **unless it has since been burned.**
  - **Burned:** released publicly in a way that spends it for live sets. **There is no fixed list of release kinds that count.** Whether a special, a clip or a podcast appearance burns a bit depends on context: reach, whether it's still available, and how much of the bit was actually shown. So every potential burn goes through a Burn review (below), and **only the user decides.** A burned bit **cannot go back to retired or any active status.**
- **Burned-material lock:** marking a bit burned freezes it as a record. It sets `locked: true`, `burned-in` (the Release page), `burned-date` and `#status/burned`, and adds a `> [!burned]` callout at the top of the page naming the release. From then on, Claude makes no edits to that page's `## Current`, `## Version history` or `## Burn record`, apart from appending to its `derived-bits` list. **New work grows from it as a new bit.** The premise and any parked branches are still usable, and only the released context and wording are spent. The new bit links back with `derived-from: [[Burned Bit]]`. Obsidian has no real file lock, so the lock is enforced by this module's operations and boundaries; the callout makes it visible when editing by hand.
- **Branching (on premise pages):** the `## Branches` section lists the directions a joke could go, A, B, C…. Each branch has a one-line description in the user's words and a status (`exploring` / `chosen` / `parked` / `dead`). A `chosen` branch becomes its own Bit page linked by `premise`, so one premise can produce several bits. `parked` branches stay on the page for later and are the first place to look for tags, callbacks, or new work growing from a burned bit. Claude's suggested branches go in a `> [!suggestion]` callout below the user's list. The user promotes the ones they want, in their own wording.
- **Bit versioning (one file per bit):** each bit page has `## Current` (the live version, in the user's words, with setup, punchline(s), tags, act-outs and segue notes) and `## Version history` (earlier versions, dated and numbered, newest first). A new version moves the old `## Current` into the history, fills a new `## Current`, and bumps `current-version`. The filename never changes, so embeds and links never break. Following core append-don't-overwrite, earlier versions are never rewritten or deleted.
- **Callbacks and ordering:** a bit declares `sets-up` (it plants something) and `callback-to` (it pays off something earlier). Segue notes (`segue-in` / `segue-out`) live in `## Current`. These links become ordering rules in `build-set`:
  1. A callback must come after the bit it refers to.
  2. If a set drops a setup bit, its callbacks are flagged as broken.
  3. A plant with no payoff in the set is flagged as a missed callback chance.
  4. A callback to a burned bit is flagged, because the audience may know the original.
  The same links answer "what could come before or after this bit" on any Bit page.
- **Performance scores:** one enum value per bit per performance, `killed | solid | soft | bombed`, recorded on the Performance page. No other metrics, such as laughs per minute. A bit's strength is a summary of its recent scores (e.g. "last 5: 3 killed, 2 solid") stored in `recent-scores`, never hand-entered or turned into a single number.
- **Wrap-up offer on context switch (prior-use check + craft feedback):** both are offered when work on a bit pauses, not while it's being written.
  - When the session moves off a bit whose draft changed in this session, Claude makes **one** offer covering whichever of the two is due. Moving off means going to another bit, a set, a premise, or anything else. A prior-use check is due when the bit has no current check (`prior-use: unchecked`, or `prior-use-version` older than `current-version`). Craft feedback is due when `feedback-version` is older than `current-version` or empty. Example: "Run a prior-use check and craft feedback on *Airport Security* while we start the next thing?" The user can accept both, either one, or neither.
  - **Timing:** never during active drafting and never on every prompt about the bit. Only at the switch, and only once per bit per switch. If the user declines, neither is offered again until the bit changes.
  - **Several pending bits:** when more than one bit is waiting at the end of a session, one combined offer covers them all.
  - **If accepted:** each accepted item runs as a background or parallel task where the agent tool supports one, and work on the next item carries on. Otherwise it waits until the current request is finished and then runs. Results are written into the bit page (`## Prior-use checks`, `## Feedback`), and a one-line summary of each is reported when it finishes. A `close-match` is reported right away and never just filed.
  - **Required gate:** a current `clear` or `similar-premise` verdict is **required** before a bit becomes `a-material`. Craft feedback is never a gate.
- **Boundaries addition:**
  - Never write into the user's joke wording. Claude's alternatives, branches and tags go in a `> [!suggestion]` callout, and craft feedback goes in a `> [!feedback]` callout. Only the user moves anything into the text.
  - Never take joke material from outside sources. Topic research produces cited notes, never joke text. Other comedians' jokes are never shown or summarized outside the prior-use check, which reports them only as overlap evidence.
  - Never run craft feedback unprompted during drafting, and never repeat a declined research or wrap-up offer until the bit changes.
  - Never send a bit's full text to a search service, for research or for prior-use checks. Use paraphrased premise and angle keywords only.
  - Never state that a bit is original. Only report what the sources checked did or didn't show.
  - Never mark a bit burned without a Burn review and the user's explicit per-bit decision. Never present a burn candidate without its evidence, or leave out a plausible candidate because it seems minor. Never edit a burned bit's page after it's locked, and never move a burned bit back to an active or retired status.
  - Never fabricate or reconstruct a transcript, and always keep the original recording link.
  - Never record a performance score the user didn't give, never mark a bit `working` without stage data behind it, and never move a bit to `a-material` without a current prior-use verdict of `clear` or `similar-premise`.
  - Never edit a Performance page after creation.
  - Flag material naming real private people (family, exes, coworkers) before it goes into a set for a recorded show, as a prompt for the user to decide on, not a block.
  - WIP discipline: an Idea or Premise column that keeps growing while Drafting stays empty is flagged as a signal to develop material, not just capture more.
- **Deadline hook:** a booked gig can be a Projects Milestone with a Tasks due date, linked to its Set page. `review` and `plan-day` then surface upcoming shows the usual way, along with the set's runtime difference and any unresolved flags.
- **Dashboard contribution:** a library summary (bit count by status, total `working` + `a-material` runtime in minutes), bits awaiting a prior-use check, any `close-match` verdicts, and the next booked gig with its set's runtime difference.
- **Independence:** `Comedy/Comedy Board.md` is this module's own board, separate from `Projects/Board.md` and from Content Production's `Content/Content Board.md`. Stacking never merges them.
- **Archive behavior:** burned bits are locked records and can't be archived or deleted, and neither can the Release pages their burn records cite. Other material (retired bits, parked premises, old sets) archives normally. A set's `status: archived` only marks the set as out of use; moving material out of the live vault is `Operation: archive`. `Comedy/Performances/` pages follow the same archive rules as `Raw/`: moved and deleted only through the archive operations, never edited.
- **Recommended plugins:** Kanban (for `Comedy/Comedy Board.md`), Bases or Dataview (for `Comedy/Comedy Library.base` and set runtime totals), Tasks (only if gigs are tracked as dated Milestones).
- **Operations:** each has its own file; read it before running the operation.
  - `Operation: develop-bit` (`ops/develop-bit.md`): turn an idea or premise into a bit: duplicate check, suggested branches, and structure for the user's own wording.
  - `Operation: feedback-bit` (`ops/feedback-bit.md`): give craft feedback on the bit's `## Current` (see Craft feedback) and set `feedback-version`.
  - `Operation: research-bit` (`ops/research-bit.md`): run topic research on a bit or premise.
  - `Operation: check-prior-use` (`ops/check-prior-use.md`): run the prior-use check above on one bit or on every bit with no current check.
  - `Operation: build-set` (`ops/build-set.md`): assemble a set for a target length: candidate bits, opener and closer, order, runtime and callback checks.
  - `Operation: log-set` (`ops/log-set.md`): record a performance: transcript if recorded, running order, a score per bit from the user, and bit updates.
  - `Operation: review-burn` (`ops/review-burn.md`): run the Burn review above for a release (checking all candidate bits) or for one bit (checking it against known releases).
  - `Operation: review-material` (`ops/review-material.md`): list stale bits, unresolved premises and parked branches worth another look.
- **Other files:** `templates.md`, read before creating any Stand-up Comedy page, or scaffolding the module.
