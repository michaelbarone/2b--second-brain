---
name: tooling
kind: core-op
load-before: init-vault plugin and tooling step; ingesting a video; running the transcript script; running a framework script
---

# Recommended plugins and tooling

## Recommended plugins

Core (every vault, regardless of active modules):

- **Bases** — built into current Obsidian versions (a core plugin toggled on, not installed) — the primary mechanism for dynamic views (Dashboard widgets, multi-lens project views, module libraries).
- **Dataview** — community plugin fallback for Obsidian versions that predate Bases, or for anyone who prefers its query syntax. Not needed alongside Bases unless the user wants both.
- **Kanban** — renders `Projects/Board.md` (and any additional topic board) as an actual Kanban board; degrades gracefully to a plain checklist without it.
- **Tasks** — required for dated/recurring Milestone checklist items on `Projects/` task pages (see `core/ops/projects.md`); without it, Milestones degrade to plain undated checklist items, and the rest of `Projects/` still works fine.
- **Tasks Calendar Wrapper** — calendar view of Tasks-plugin due dates across every board; confirmed to read Tasks plugin's native emoji date format, unlike Full Calendar, which does not.

Module-specific plugins are listed in each module's own `module.md` (e.g. Kanban for board-based modules, PDF++ and a web clipper for the Research base module). `Operation: init-vault`'s plugins-and-tooling step consolidates core + whichever modules were selected into one list.

**What Claude can and can't check:** a vault's `.obsidian/community-plugins.json` lists enabled community plugins by ID, and `.obsidian/plugins/<id>/` shows what's installed (even if disabled); `.obsidian/core-plugins.json` shows which built-in core plugins (like `bases`) are toggled on. Claude can read these directly and report what's already present versus missing — genuinely useful, not a guess. What Claude **cannot** do is install or enable a community plugin itself: that requires the user acting inside Obsidian's own UI (Settings → Community plugins → Browse → search by name → Install → Enable). Browser-extension-based tools (e.g. Obsidian Web Clipper, which runs in Chrome/Firefox, not inside the vault) never show up in `.obsidian/` at all — Claude can recommend them but can't verify whether they're installed.

## Framework scripts

Some core features and modules ship Python scripts inside the framework: `core/scripts/` (settings, safe file writes, vault paths, the source registry, visibility, scheduling) and `modules/<slug>/scripts/`. Unlike downloaded content, they're checked against the release manifest's sha256 when the framework is installed, so they run from where they're installed.

- **Running:** `<python command> -E -P _2b/framework/<path>/<name>.py <command> --vault <vault root> [options]`, from any folder. The Python command is the one `_2b/health.json` records for this machine (`python`, `py -3` or `python3`); with no record, `Operation: health`'s runtime check finds it. Python 3.11 or later.
- **Reading the result:** JSON on stdout; messages on stderr. Exit code 0 means done, 1 an error (the JSON's `error` says what), 2 that the script needs the user's input (the JSON says what to ask). `--help` prints a script's usage; an option its usage doesn't name is refused with exit 2 before anything is read or written, so never pass one it doesn't list.
- **What they touch:** only paths inside the vault that their module owns (its folders, its file in `_2b/config/`, its `Routines/` entries), written by atomic replace under a lock file; never `_2b/framework/`. A script given a path outside the vault refuses it.
- **Standard library only,** unless the module declares a package in its `needs` frontmatter (see `core/ops/health.md`); packages are installed only on the user's yes, as below, never into the vault.
- **No Python:** say so once, and follow the fallback the operation gives. A step its module marks script-only (such as editing a shared document under revision control) is skipped and reported, never done by hand.

## Recommended tooling (not Obsidian plugins)

Tools that run on the user's computer rather than inside Obsidian, so they never appear in `.obsidian/` and are not installed through Obsidian's settings. Each is optional, and every operation that uses one has a fallback without it.

### youtube-transcript-api (Python library)

Fetches YouTube captions directly, with no browser and no login. It's the first transcript tier in `Operation: ingest`'s video steps, and what lets an unattended `check-watchlist` run get transcripts at all.

- **Limits:** it's unofficial and can break when YouTube changes. YouTube often blocks cloud and datacenter IP addresses (`RequestBlocked` / `IpBlocked` errors), while home connections usually work. A video with captions disabled has no transcript to fetch. Auto-generated captions mishear names, acronyms and dollar figures, so check any of those before relying on them in a claim.
- **Check:** `python -m pip show youtube-transcript-api` (gives the version), or `python -c "from importlib.metadata import version; print(version('youtube-transcript-api'))"`. The library has no `__version__` attribute. On Windows, use `py` if there's no `python` command. Versions 1.x use `YouTubeTranscriptApi().fetch(video_id, languages=["en"])`, returning segments with `.start` (seconds) and `.text` and an `.is_generated` flag. Versions 0.x used the static `YouTubeTranscriptApi.get_transcript(...)` instead, so check which is installed.
- **Install, only on the user's yes:** if it's missing, offer once to install it with `python -m pip install --user youtube-transcript-api`, saying what it is and that it goes into the user's Python, not the vault. If pip refuses with an `externally-managed-environment` error (Homebrew Python, many Linux distributions), offer instead to create a virtual environment in the user's home folder (e.g. `~/.2b-tools/venv`) and install it there. Never install anything into the vault folder. If the user declines, use the browser and paste fallbacks, and don't ask again in the same session.
- **Once installed,** add it to `Ecosystem.md`: purpose (YouTube transcript retrieval), cost free, status, and where it's installed (user Python or the virtual environment's path).
- **Running Python on downloaded content:** keep scripts and output in a temporary folder outside the vault, and run with `python -E -P` (Python 3.11 or later), which ignores `PYTHON*` environment variables and keeps the script's folder and the current folder off the import path. Don't use `-I` with a `--user` install: it also hides the user's site-packages, so the import fails. With the virtual environment, run its own Python with `-I`.

**Reference script.** Copy it into a temporary folder outside the vault, then run `python -E -P yt_fetch.py videos <out-dir> [--pace SECONDS] <video IDs or URLs>`, `python -E -P yt_fetch.py playlist <playlist ID or URL>`, or `python -E -P yt_fetch.py channel <channel URL, @handle or channel ID>`. For each video it writes `<id>.json` (title, channel, `published`, `duration`, description, whether it's upcoming, `transcript` line, suggested filename, or a `transcript-error`), `<id>.transcript.md` (the paragraph body, in the format Conventions gives) and, when there's a transcript, `<id>.raw.md`: the whole Raw page, with the core and video frontmatter and the body under `## Transcript`.
- **Never retype a transcript.** Placing a long transcript by having the model write it out costs several times what reading it does. Instead, finish the staged `<id>.raw.md` in the temporary folder: add the fields enabled modules put on a Raw source, fix `author` to the creator's Entity page name if it differs from the channel name, and add the caption-error note above `## Transcript`. Then copy it into `Raw/` under its suggested filename with a shell command. The page is created when it lands in `Raw/`, so these edits come before that, never after.
- **Pacing and blocks:** videos are fetched one at a time with `--pace` seconds between them (default 10). On `RequestBlocked` or `IpBlocked` it waits 60, 120 and then 240 seconds, retrying after each wait. If it's still blocked, it stops and writes the remaining IDs to `<out-dir>/pending.txt`. A rerun on the same folder skips videos whose transcript was already fetched, so a run can be resumed from `pending.txt`.
- **Playlist mode** prints the video IDs and warns when the count differs from the number the playlist page states.
- **Channel mode** prints each of the channel's playlists as `ID`, video count and title, read from the Playlists tab (whose items YouTube now renders as `lockupViewModel` entries). It's used by `check-watchlist`'s back-catalog mode.

```python
"""Fetch YouTube metadata and timestamped transcripts, or list a playlist's videos or a channel's playlists.

Usage (run with -E -P, from a folder outside the vault):
  python -E -P yt_fetch.py videos <out-dir> [--pace SECONDS] <video-id-or-url> [...]
  python -E -P yt_fetch.py playlist <playlist-id-or-url>
  python -E -P yt_fetch.py channel <channel-url | @handle | channel-id>
"""
import json, re, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}
BACKOFF = [60, 120, 240]  # seconds to wait after a block before each retry


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def video_id(s):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([\w-]{11})", s)
    return m.group(1) if m else s


def safe_name(title):
    title = title.replace("/", " per ").replace(":", " -")
    return re.sub(r'[\\*?"<>|]', "", title).strip()


def stamp(sec):
    m, s = divmod(int(sec), 60)
    return f"{m:02d}:{s:02d}", f"{m:02d}{s:02d}"


def metadata(vid):
    url = f"https://www.youtube.com/watch?v={vid}"
    meta = {"video-id": vid, "source-url": url}
    try:
        o = json.loads(get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url)))
        meta.update(title=o.get("title"), channel=o.get("author_name"))
    except Exception as e:
        meta["oembed-error"] = repr(e)
    try:
        page = get(url)
        m = re.search(r"ytInitialPlayerResponse\s*=\s*(\{.+?\});(?:var|</script>)", page, re.S)
        p = json.loads(m.group(1))
        mf = p.get("microformat", {}).get("playerMicroformatRenderer", {})
        meta["published"] = (mf.get("publishDate") or "")[:10]
        meta["duration"] = stamp(p["videoDetails"]["lengthSeconds"])[0]
        meta["description"] = p["videoDetails"].get("shortDescription", "")
        meta["upcoming"] = bool(p["videoDetails"].get("isUpcoming"))
        meta["playability"] = p.get("playabilityStatus", {}).get("status")
    except Exception as e:
        meta["watch-page-error"] = repr(e)
    return meta


def transcript(vid):
    from youtube_transcript_api import YouTubeTranscriptApi
    if hasattr(YouTubeTranscriptApi, "fetch"):  # 1.x
        t = YouTubeTranscriptApi().fetch(vid, languages=["en"])
        return [(s.start, s.text) for s in t], t.is_generated
    rows = YouTubeTranscriptApi.get_transcript(vid, languages=["en"])  # 0.x; no is_generated
    return [(r["start"], r["text"]) for r in rows], None


def blocked(e):
    return any(c.__name__ in ("RequestBlocked", "IpBlocked") for c in type(e).__mro__)


def paragraphs(segments, span=30):
    out, start, buf = [], None, []
    for t, text in segments:
        text = " ".join(text.split())
        if start is None or t >= start + span:
            if buf:
                out.append((start, buf))
            start, buf = t, []
        if text:
            buf.append(text)
    if buf:
        out.append((start, buf))
    lines = []
    for t, buf in out:
        shown, block = stamp(t)
        lines.append(f"[{shown}] {' '.join(buf)} ^t{block}")
    return "\n\n".join(lines)


def raw_page(meta, body):
    q = lambda v: json.dumps(v or "", ensure_ascii=False)  # a JSON string is a valid YAML scalar
    title = safe_name(meta.get("title") or meta["video-id"])
    today = date.today().isoformat()
    fm = [
        "---", "type: source", f"created: {today}", f"updated: {today}",
        "tags: [type/source, status/active]", "aliases: []", "source-type: video",
        f"source-url: {meta['source-url']}",
        "author: " + q(f"[[{meta['channel']}]]" if meta.get("channel") else ""),
        f"published: {meta.get('published', '')}", f"video-id: {meta['video-id']}",
        f"duration: {q(meta.get('duration'))}", f"transcript: {q(meta.get('transcript'))}", "---",
    ]
    return "\n".join(fm) + f"\n\n# R - {title}\n\n## Transcript\n\n{body}\n"


def videos(out_dir, args):
    pace = 10.0
    if "--pace" in args:
        i = args.index("--pace")
        pace = float(args[i + 1])
        args = args[:i] + args[i + 2:]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ids = list(dict.fromkeys(video_id(a) for a in args))
    for n, vid in enumerate(ids):
        done = out / f"{vid}.transcript.md"
        if done.exists() and done.stat().st_size > 0:
            print(vid, "already fetched", sep="\t")
            continue
        if n:
            time.sleep(pace)
        meta = metadata(vid)
        meta["suggested-filename"] = "R - " + safe_name(meta.get("title") or vid) + ".md"
        body, waits = "", list(BACKOFF)
        while True:
            try:
                segs, generated = transcript(vid)
                kind = {True: "auto-generated", False: "creator-provided", None: "unknown-type"}[generated]
                meta["transcript"] = f"{kind} English captions (YouTube), fetched {date.today()}"
                meta.pop("transcript-error", None)
                body = paragraphs(segs)
                break
            except Exception as e:
                # e.g. TranscriptsDisabled, NoTranscriptFound, VideoUnavailable, RequestBlocked, IpBlocked
                meta["transcript-error"] = type(e).__name__
                if not blocked(e):
                    break
                if not waits:
                    (out / f"{vid}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
                    (out / "pending.txt").write_text("\n".join(ids[n:]) + "\n", encoding="utf-8")
                    print(f"BLOCKED: stopped; {len(ids) - n} IDs written to {out / 'pending.txt'}", file=sys.stderr)
                    return
                w = waits.pop(0)
                print(f"{vid}\t{type(e).__name__}; waiting {w}s", file=sys.stderr)
                time.sleep(w)
        (out / f"{vid}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        done.write_text(body, encoding="utf-8")
        if body:
            (out / f"{vid}.raw.md").write_text(raw_page(meta, body), encoding="utf-8")
        print(vid, "ok" if body else meta.get("transcript-error"), sep="\t")
    (out / "pending.txt").unlink(missing_ok=True)


def playlist(pl):
    m = re.search(r"list=([\w-]+)", pl)
    page = get("https://www.youtube.com/playlist?list=" + (m.group(1) if m else pl))
    ids = list(dict.fromkeys(re.findall(r'"videoId":"([\w-]{11})"', page)))
    print("\n".join(ids))
    stated = re.search(r'"content":"([\d,]+) videos?"', page)
    stated = int(stated.group(1).replace(",", "")) if stated else None
    print(f"found {len(ids)}, playlist says {stated}", file=sys.stderr)
    if len(ids) >= 100 or (stated and stated != len(ids)):
        print("WARNING: counts differ or 100+ found; list may be incomplete", file=sys.stderr)


def channel(ch):
    if re.fullmatch(r"UC[\w-]{22}", ch):
        base = "https://www.youtube.com/channel/" + ch
    elif ch.startswith("@"):
        base = "https://www.youtube.com/" + ch
    else:
        base = re.sub(r"/(featured|videos|playlists|streams|shorts)?/?$", "", ch.split("?")[0])
    page = get(base + "/playlists")
    m = re.search(r"ytInitialData\s*=\s*(\{.+?\});</script>", page, re.S)
    found = {}

    def walk(o):
        if isinstance(o, dict):
            lv = o.get("lockupViewModel")
            if isinstance(lv, dict) and lv.get("contentType") == "LOCKUP_CONTENT_TYPE_PLAYLIST":
                title = lv.get("metadata", {}).get("lockupMetadataViewModel", {}).get("title", {}).get("content", "")
                count = re.search(r'"text": "([\d,]+) (?:videos?|episodes?|lessons?)"', json.dumps(lv))
                found.setdefault(lv.get("contentId"), (count.group(1).replace(",", "") if count else "?", title))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(json.loads(m.group(1)))
    for pid, (count, title) in found.items():
        print(pid, count, title, sep="\t")
    print(f"found {len(found)} playlists (only the first page of the tab; a very large channel may need browser automation)", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "videos":
        videos(sys.argv[2], sys.argv[3:])
    elif len(sys.argv) == 3 and sys.argv[1] == "playlist":
        playlist(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "channel":
        channel(sys.argv[2])
    else:
        sys.exit(__doc__)
```
