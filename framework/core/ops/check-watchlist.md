---
name: check-watchlist
kind: core-op
load-before: Operation: check-watchlist; the session-start watchlist reminder; editing Routines/Watchlists.md
commands:
  - {"name": "check-watchlist", "args": "<playlist | all | due | back-catalog <channel or playlist> [max-size]>", "description": "Ingest new videos from watched YouTube playlists, or a channel's back catalog once"}
---

# Operation: check-watchlist \<playlist name | "all" | "due" | back-catalog \<channel or playlist\> [max-size]\>

Watches YouTube playlists for new videos and ingests them automatically (and, in back-catalog mode, ingests a channel's existing videos once; see below). This is the one place `ingest` runs without asking first — being added to `Routines/Watchlists.md` **is** the user's upfront authorization for that specific playlist, which is a narrower and more deliberate act than the blanket web content `digest` touches and never auto-ingests.

1. Read `Routines/Watchlists.md`; operate on the named playlist, every `status: active` row if "all", or only the active rows past their cadence if "due" (what a scheduled job runs: `Routines/` page with `operation: check-watchlist due`, see `core/ops/schedule.md`).
2. For each playlist, get its current video list. Try a plain fetch of `https://www.youtube.com/playlist?list=<id>` first: the page's embedded `ytInitialData` holds each video's ID as `"videoId":"..."`. Keep each ID once, in page order (the reference script's playlist mode does this). This covers only about the first 100 videos, so if about 100 IDs come back, or fewer or more than the video count the page states, treat the list as possibly incomplete: note it in that row's Notes and use browser automation to read the full list (a mismatch can also mean private or unavailable videos, which the page counts but doesn't list). If the plain fetch fails, use browser automation to open the playlist page and read off video titles/links. If that fails too, log the failure in that row's Notes, leave `status` as-is, and move on to other playlists rather than blocking the whole run.
3. For each video found, determine if it's new by matching **video ID** (not raw URL string — `youtu.be/X`, `youtube.com/watch?v=X`, and a URL with extra query params all refer to the same video) against every `Raw/` page's `video-id`, or its `source-url` for older pages without one. Skip anything already present. Also skip scheduled streams and premieres that haven't aired (the watch page's `isUpcoming`, or "This live event will begin in…"); a later run picks them up. A row's Notes may add its own skip rule, e.g. clips with nothing beyond their parent video.
4. For each new video, run `Operation: ingest`. Fetch every new video's transcript first, in one paced script run, then ingest them one at a time. With delegation (`core/ops/delegation.md`), each video goes to its own ingester subagent, one after another, never at once, and the main session updates `Wiki/Index.md` once, after the last; `Wiki/Log.md` gets one line per video. Its `youtube-transcript-api` tier needs no one present, so most unattended runs get full transcripts; an unattended run never installs the library, though, since that needs the user's yes. **Pace the transcript fetches:** one video at a time, with a pause between them (the reference script's `--pace`, default 10 seconds). On `RequestBlocked` or `IpBlocked`, stop using the library for this run: the script waits and retries with growing pauses, then stops and writes the remaining IDs to `pending.txt`. Record those IDs in the row's Notes as pending. They're fetched first on the next run, and the script skips any video whose transcript was already fetched. Don't run browser automation for transcripts at the same time as the library; YouTube throttles that too. A pending video isn't a `needs-transcript` stub; the stub below is only for a video that failed at every tier for another reason. One change to the video-URL fallback order, since a scheduled run has no one to ask: if oEmbed metadata succeeds but every transcript tier fails (library missing or blocked, browser automation unavailable or unreliable, captions disabled), **do not wait for a paste.** Save the `Raw/`/`Summary` pages from metadata alone, set `status: needs-transcript` in their frontmatter, and add a card linking the page to `Projects/Board.md`'s Idea column so it surfaces for the user to paste the transcript later. Nothing is silently lost or silently skipped. (This unattended fallback applies only to scheduled/unattended runs — if the user triggers `check-watchlist` interactively in a live session, the normal `ingest` fallback, including asking them to paste, still applies.)
5. Update the playlist's row in `Routines/Watchlists.md`: `last-checked` date and a one-line run summary (e.g. "3 new, 1 needs-transcript, 2 pending").
6. Append to `Wiki/Log.md`.

**Back-catalog mode** (`check-watchlist back-catalog <channel or playlist> [max-size]`): a one-off ingest of a channel's existing playlists, run only when the user asks. It doesn't add a Watchlists row; the run is recorded in that page's run log.

1. List the channel's playlists with their video counts (the reference script's `channel` mode reads the channel's Playlists tab). For a single playlist, list its videos. When the user names a person or channel rather than giving a URL, ID or handle, first resolve it at `exhaustive` (`core/ops/search.md`, playbook person → channel), starting from the person's Entity page, and confirm the pick with the user, showing the runner-up, before listing anything.
2. Take playlists with fewer than `max-size` videos (default 20) in full. List the larger ones for the user to pick from.
3. Combine the video IDs, keeping each once, and drop any already in the vault (by `video-id`).
4. Show the total and the estimated time at the current pace. Confirm before ingesting.
5. Ingest with the same pacing and back-off as step 4 above. Record private, unplayable or unavailable videos as skipped, with the reason.
6. Report counts (ingested, already present, skipped, pending), add a dated entry to the run log, and append to `Wiki/Log.md`.

**With a clock** (`core/ops/schedule.md`): a daily job running `check-watchlist due`, or `run-due` itself when no such job exists, checks each playlist on its cadence, and the session-start reminder below is skipped while the clock is ticking. The unattended fallbacks in step 4 are unchanged.

**Without a live scheduled task:** cadence still matters even with no real automation behind it — enforce it as a session-start reminder instead. The first time in a session that Claude does substantive work in this vault, check every `active` playlist's `last-checked` against its `cadence`. If today is past the next-due date, say so plainly before getting into whatever else was asked, and offer to run `check-watchlist` right then. This is a standing instruction Claude follows because it's read here, not a technical hook — but it means a watchlist never silently goes stale just because no one remembered to check it.

`Routines/Watchlists.md` format — one consolidated file, not one page per playlist (a deliberate exception to `Routines/`'s usual one-page-per-routine convention, made because a table of watched playlists is easier to scan and maintain as a single list):

```
---
type: routine
tags: [routine, watchlist]
status: active
---

# Watchlists

| Playlist | URL | Cadence | Status | Last checked | Notes |
|---|---|---|---|---|---|
| <name> | <playlist URL> | daily / weekly / etc. | active / paused | <date> | |

## Run log
```

To watch a whole channel, use its uploads playlist: the channel ID `UC…` with `UC` replaced by `UU` (e.g. `UCabc…` → `https://www.youtube.com/playlist?list=UUabc…`).

If Content Production is active, videos ingested from a watchlist use that module's `External Sources/` naming (`EXT - <Creator> - <Title>.md`) instead of plain `Raw/`, per `ingest` step 1's existing module-subtype rule.
