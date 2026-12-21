"""JSON stores with atomic writes and a lock file, for 2b framework scripts.

Imported by other scripts, never run on its own. A write goes to a temporary file in the same folder and
replaces the target in one step, so a crash never leaves half a file. update_json holds a lock file
(<name>.lock beside the target) while it reads, changes and writes, so a scheduled run and an on-demand
run can't overwrite each other's changes. A lock older than STALE_SECONDS is taken to be left over from
a run that crashed, and is removed.
"""
import json, os, tempfile, time
from contextlib import contextmanager
from pathlib import Path

WAIT_SECONDS = 30
STALE_SECONDS = 600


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


def read_json(path, default=None):
    p = Path(path)
    if not p.is_file():
        return default
    return json.loads(p.read_text(encoding='utf-8'))


def write_json(path, data):
    """Write data as JSON (2-space indent, LF, UTF-8) by atomic replace."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=p.name + '.', suffix='.tmp', dir=p.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        os.replace(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def update_json(path, fn, default=None):
    """Under the lock: read path (or default), pass it to fn, write what fn returns, and return that."""
    with lock(path):
        data = fn(read_json(path, default))
        write_json(path, data)
        return data
