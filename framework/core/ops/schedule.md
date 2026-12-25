---
name: schedule
kind: core-op
load-before: Operation: schedule, run-due, pending; adding a schedule to a Routines/ page; an operation that sets a trigger; the session-start pending-queue line
commands:
  - {"name": "schedule", "args": "[setup | list | add | remove]", "description": "Set up the clock and manage scheduled jobs and triggers"}
  - {"name": "run-due", "args": "[from-tick]", "description": "Run the scheduled jobs and triggers that are due now"}
  - {"name": "pending", "args": "", "description": "Go through what unattended runs left waiting for the user"}
---

# Operation: schedule, run-due and pending

Lets operations run later or on a cadence instead of only when the user calls them. Recurring jobs are `Routines/` pages; one-off and relative triggers are entries in `Routines/Triggers.json`; whatever an unattended run can't do on its own waits in `Routines/Pending.md`. The user's own scheduler calls one command every few minutes, and that command starts an agent only when something is due. Any vault and module can use it.

Script: `<python command> -E -P _2b/framework/core/scripts/schedule.py <command> --vault <vault root>` (the Python command recorded in `_2b/health.json` for this machine). Its commands are listed in the script's header. Settings: `_2b/config/schedule.json`, changed through `Operation: config schedule`.

## Jobs, triggers and the clock

- **A scheduled job** is a `Routines/` page whose frontmatter has `operation` (what to run, with arguments, e.g. `check-watchlist due`). Its timing:
  - `every`: `15m`, `2h`, `1d` or `1w`, counted from the last run (for a job never run, from when its page was written, so a new every-4-weeks job first comes due four weeks later).
  - Or `at`: times of day (`["07:30", "16:30"]`), with an optional `window` (how long after a slot it may still run; default `12h`).
  - Optional `days` (`[mon, tue, wed, thu, fri]`) for either.
  - **Holidays:** no job runs on a date in the schedule's `holidays` setting unless its page says `on-holidays: run`. The list is kept current by the operations that know the dates (Meeting Cadence's prep adds holidays from the calendar); a skipped slot is not reported as missed.
  - Also: `unattended` (`run`, the default, or `propose-only`: everything it would write goes to the pending queue instead), `on-missing-source` (`continue` or `hold`; default from settings) and `status` (`active` or `paused`).
  - The script writes `last-run` and `last-result`.
  - Missed runs of an `every` job run once, not once per missed run. A slot past its window is reported as missed and not run.
  - A `Routines/` page without `operation` is a plain note about a routine; `Watchlists.md` and `Daily Ritual.md` keep their own formats.
  - **Times** are in the schedule's `timezone` setting (an IANA name; empty means this computer's), so a vault used from a computer set to another zone still runs at the user's times. A slot before the job's page was written is never reported as missed or due.
  - **Page layout** (the frontmatter carries the job; the body says what it's for):

    ```markdown
    ---
    type: routine
    created: <YYYY-MM-DD>
    updated: <YYYY-MM-DD>
    tags: [type/routine, status/active]
    aliases: []
    operation: prep-meetings
    at: ["07:30"]
    days: [mon, tue, wed, thu, fri]
    status: active
    ---

    # Morning meeting prep

    Prepares the day's meetings before work starts.
    ```
- **A trigger** is one entry in `Routines/Triggers.json`, added, changed and finished only through the script, which rewrites the readable `Routines/Triggers.md` after each change. Never edit either file by hand.
  - `when`: either `{"at": "<time>"}`, or an offset from an event, `{"event": {"source": "<source id>", "id": "<event id>", "start": "<time>", "end": "<time>", "anchor": "start"}, "offset": "-15m"}`.
  - `recheck: true` (for event triggers): re-read the event before running.
  - `expires`: default the event's start for a trigger before it, otherwise 24 hours after `when`. A trigger past its expiry is marked expired, never run late.
  - Also `operation`, `context` (page paths it needs), `created-by` (the operation that set it), `visibility`.
  - An operation that sets a trigger, such as a meeting wrap's "ask again in two weeks", says so in its report, naming when it will run.
- **The clock** (`clock` in settings):
  - `scheduler`: the user's own scheduler (Windows Task Scheduler, cron, launchd, or an agent's scheduled task running on this machine) calls `schedule.py tick` every `interval` minutes.
  - `tick` exits quietly when nothing is due. When something is, it starts `agent-command` with the prompt `Operation: run-due from-tick`, holding the run lock while the agent runs.
  - `manual` (the default): nothing runs on its own. Session start offers `Operation: run-due` when something is due.
- **Telling the user what to call:** `schedule.py reminder` gives the exact `tick` command for this machine, a ready-to-paste example for its scheduler, and the interval. Show it in full:
  - at `schedule setup`
  - when a job or trigger is added while no clock is set (`add-trigger` returns it in full once a day, and a short `reminder-note` otherwise)
  - in `health` while no clock is set or the clock hasn't ticked within twice its interval, naming any jobs missed meanwhile.
- **Machines:** `machines` lists machine names (as in `_2b/health.json`) in priority order; empty means any machine.
  - A machine not on the list never runs scheduled work.
  - A machine stands by while one higher on the list has ticked within twice the interval.
  - Every tick is recorded in `_2b/schedule-state.json`.
- **The run lock** is `_2b/run-due.lock`, shared by `tick` and on-demand runs.
  - A lock older than `lock-stale-minutes` is cleared.
  - `done` refuses an entry that already ran, so two machines that missed each other's state through sync delay don't record the same entry twice.

## Unattended rules

A run started by the clock has no one to ask. In it, an operation:

- **May:**
  - read sources
  - save Raw records and write what the operation would write anyway under its own rules (summaries, facts, its own bookkeeping); `check-watchlist`'s standing authorization still applies, and nothing new is authorized
  - update `Routines/`
  - write to `Inbox/`
- **May not, and queues instead** (one pending item each):
  - send a message
  - edit a shared or external document
  - move, delete or archive a page
  - change settings or `2b-instructions.md`
  - widen a page's visibility
  - install anything
  - ask a question the operation would put to the user
- **A missing source** (unreachable, not connected or permission denied):
  - `continue`: carry on with what is reachable and say in the output which source was missing.
  - `hold`: stop that entry, record it as `held` and queue a pending item.
  - An unreachable source is never read as "nothing happened".
- **Visibility** (`core/ops/visibility.md`) and the source line (`core/ops/sources.md`) apply as in a live session.

## Operation: run-due \[from-tick\]

1. **Lock:** unless started by the clock (`from-tick`: the clock already holds it), `schedule.py lock take`. If another run holds it, say who and since when, and stop.
2. **What is due:** run `schedule.py prune`, then `schedule.py due`. Run each entry oldest first, and playlists in `watchlists-due` as one `check-watchlist due`. On demand, show the list first and confirm; from the clock, go ahead.
3. **For each entry:**
   - **Recheck event triggers:** re-read the event from its source.
     - Moved: `update-trigger` with the new time, and skip it if no longer due.
     - Cancelled: `drop-trigger --reason cancelled`.
     - Source unreachable: follow the missing-source rule.
   - **Run the operation:** load its file as usual and run it under the unattended rules (from the clock, or for a `propose-only` job). On demand with the user present, it runs as a normal session.
   - **Record it:** `done <id> --result "<one line>"`, with `--status held` or `--status failed` where that applies.
4. **Notify:** if anything needs the user (pending items added, a failure, a hold), send one notice over `notify` when it isn't `none`. Name only the job or meeting, what is ready and how many items wait; never content from a private source.
5. **Release the lock** (if this run took it), and add one `Wiki/Log.md` line: the entries run, held and failed, and how many pending items were added.

## Operation: pending

Goes through `Routines/Pending.md` with the user.

- **Format:** newest first, above a `## Handled` heading. Each item is:
  - a `### <date> <job or trigger>: <short title>` heading
  - then what it proposes and why
  - the pages and meeting it belongs to
  - the source line of the run that made it.
- **Stale items:** an item tied to a meeting that has already passed is marked stale when shown.
- **For each item,** the user chooses:
  - apply: do it now, under the normal rules, with the usual confirmations
  - edit, then apply
  - skip: keep it for later
  - drop.
- **Handled items** move under `## Handled` with the outcome and date. Lines there older than 90 days may be removed.
- **Session start** says how many items wait (see the kernel).

## Operation: schedule \[setup | list | add | remove\]

- **`setup`:**
  1. Ask for the clock (`scheduler` or `manual`), the interval, and the machines in priority order (offer this machine's name).
  2. Ask for the agent command. Suggest one for the agent in use, as a non-interactive run in the vault folder that is allowed to edit files there, with `{prompt}` where the prompt goes. Check its exact flags against that agent's own documentation before writing it.
  3. Ask for the notification channel: `none`, or a registered source.
  4. Write each setting through `Operation: config schedule` (dry run, before and after, yes), then show the reminder.
- **`list`:** `schedule.py list`: jobs with their next run, waiting triggers, and the number of pending items.
- **`add`:**
  - A job: write or edit its `Routines/` page frontmatter on the user's yes.
  - A trigger: `add-trigger`, with the JSON on stdin. One identical to a waiting trigger (same operation, due time, event and context) isn't added again: the existing one comes back with `existing: true`.
  - Show the reminder if `add-trigger` returns one.
- **`remove`:**
  - A job: set `status: paused`, or remove its `operation` field, on yes.
  - A trigger: `drop-trigger <id> --reason "<why>"`.

Log every change in one `Wiki/Log.md` line.
