"""JSON stores, page reads and atomic writes with a lock file, for 2b framework scripts.

Imported by other scripts, never run on its own (run directly, it prints this text). A write goes to a temporary file in the same folder and
replaces the target in one step, so a crash never leaves half a file. update_json holds a lock file
(<name>.lock beside the target) while it reads, changes and writes, so a scheduled run and an on-demand
run can't overwrite each other's changes. A lock older than STALE_SECONDS is taken to be left over from
a run that crashed, and is removed. A replace that finds the target briefly held (a sync client or an
editor reading it) is retried for a few seconds before it fails, and so is a read (read_text). Once a file is written, the empty-folder
placeholders (.gitkeep) in its folder and the folders above it, up to the vault root, are removed: git
keeps those folders through the file now.
"""
import json, os, tempfile, time
from contextlib import contextmanager
from pathlib import Path

WAIT_SECONDS = 30
STALE_SECONDS = 600
REPLACE_TRIES = 10
REPLACE_PAUSE = 0.3


class LockTimeout(Exception):
    pass


@contextmanager
def lock(path, wait=WAIT_SECONDS):
    """Hold <path>.lock while the block runs."""
    lp = Path(str(path) + '.lock')
    lp.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + wait
    while True:
        try:
            fd = os.open(lp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f'{os.getpid()}\n'.encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - lp.stat().st_mtime > STALE_SECONDS:
                    lp.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() > deadline:
                raise LockTimeout(f'{lp} is held by another run; try again shortly')
            time.sleep(0.2)
    try:
        yield
    finally:
        lp.unlink(missing_ok=True)


def replace_file(tmp, target):
    """os.replace, retried while the target is briefly held by another program (Windows reports that as
    PermissionError); the temporary file is removed if it still fails."""
    for i in range(REPLACE_TRIES):
        try:
            os.replace(tmp, target)
            return
        except PermissionError:
            if i == REPLACE_TRIES - 1:
                Path(tmp).unlink(missing_ok=True)
                raise
            time.sleep(REPLACE_PAUSE)


def drop_placeholders(p):
    """Remove .gitkeep from p's folder and each folder above it up to the vault root (the folder holding
    2b-instructions.md); a file outside a vault changes nothing."""
    d = Path(p).resolve().parent
    chain = [d, *d.parents]
    root = next((i for i, x in enumerate(chain) if (x / '2b-instructions.md').is_file()), None)
    for x in chain[:root] if root else []:
        try:
            (x / '.gitkeep').unlink(missing_ok=True)
        except OSError:
            pass  # a placeholder that can't go now goes with a later write


def page_head(path, kind, today, tags=None):
    """The kernel's frontmatter for a generated page, in order (type, created, updated, tags, aliases), keeping
    the page's own created date; the caller adds its own fields and the closing ---."""
    import re
    m = re.search(r'^created: (\S+)$', read_text(path, None), re.M) if Path(path).is_file() else None
    tags = tags or [f'type/{kind}', 'status/active']
    return ['---', f'type: {kind}', f'created: {m[1] if m else today}', f'updated: {today}', f'tags: [{", ".join(tags)}]', 'aliases: []']


def write_text(path, text):
    """Write text exactly as given (no newline translation) by atomic replace, creating folders."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=p.name + '.', suffix='.tmp', dir=p.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        replace_file(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    drop_placeholders(p)


def read_text(path, newline=''):
    """A file's text, retried while another program briefly holds it; a UTF-8 byte-order mark (which some
    editors and Windows PowerShell 5.1 write) is dropped. newline='' keeps line endings as they are; None
    reads them as \\n."""
    for i in range(REPLACE_TRIES):
        try:
            with open(path, encoding='utf-8-sig', newline=newline) as f:
                return f.read()
        except PermissionError:
            if i == REPLACE_TRIES - 1 or Path(path).is_dir():
                raise
            time.sleep(REPLACE_PAUSE)


def read_json(path, default=None):
    p = Path(path)
    if not p.is_file():
        return default
    return json.loads(read_text(p, None))


def write_json(path, data):
    """Write data as JSON (2-space indent, LF, UTF-8) by atomic replace."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=p.name + '.', suffix='.tmp', dir=p.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        replace_file(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    drop_placeholders(p)


def update_json(path, fn, default=None):
    """Under the lock: read path (or default), pass it to fn, write what fn returns, and return that."""
    with lock(path):
        data = fn(read_json(path, default))
        write_json(path, data)
        return data


if __name__ == '__main__':
    import sys
    print(__doc__)
    sys.exit(0 if '--help' in sys.argv[1:] or '-h' in sys.argv[1:] else 2)
