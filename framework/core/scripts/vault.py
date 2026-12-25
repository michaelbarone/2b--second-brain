"""Vault paths, machine name and the health record, for 2b framework scripts.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/vault.py info --vault <vault root>
  python -E -P _2b/framework/core/scripts/vault.py record-health --vault <vault root> < result.json

info           prints this machine's name, the Python running the script, and the installed release.
record-health  reads one health result (a JSON object) on stdin and stores it in _2b/health.json
               under this machine's name, keeping other machines' results.

Output is JSON on stdout; messages go to stderr. Exit codes: 0 done, 1 error, 2 needs the user's input.
Every script takes --help (its usage) and refuses an option its usage doesn't name (check_options).
Other scripts import this file: put core/scripts/ on sys.path by its path relative to the script.
"""
import json, platform, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import datetime, timezone
from pathlib import Path

MIN_PYTHON = (3, 11)


class VaultError(Exception):
    """A problem the caller should report and stop on (exit code 1)."""


def check_options(args, doc):
    """--help prints the script's usage and exits 0; an option the usage text doesn't name stops the script
    (exit 2) before it reads or writes anything, so a mistyped preview flag can never write."""
    if '--help' in args or '-h' in args:
        print(doc)
        sys.exit(0)
    import re
    known = set(re.findall(r'--[a-z][a-z0-9-]*', doc or '')) | {'--vault', '--framework'}
    bad = sorted({a for a in args if a.startswith('--') and a not in known})
    if bad:
        print(json.dumps({'error': f'unknown option {", ".join(bad)}: run with --help for the usage'}))
        sys.exit(2)


def error_text(e):
    """The message for an error a script stops on; a folder given where a file belongs says so plainly
    (Windows reports opening a folder as permission denied)."""
    name = getattr(e, 'filename', None)
    if isinstance(e, OSError) and name and Path(name).is_dir():
        return f'{name} is a folder, not a file'
    return str(e)


def find_root(start):
    """The vault root: the nearest folder at or above start holding 2b-instructions.md."""
    p = Path(start).resolve()
    for d in [p, *p.parents]:
        if (d / '2b-instructions.md').is_file():
            return d
    raise VaultError(f'no 2b-instructions.md at or above {p}')


def root_from_args(args):
    """--vault <path> from an argument list (required), resolved and checked."""
    if '--vault' not in args:
        raise VaultError('--vault <vault root> is required')
    i = args.index('--vault')
    if i + 1 >= len(args):
        raise VaultError('--vault needs a path')
    root = Path(args[i + 1]).resolve()
    if not (root / '2b-instructions.md').is_file():
        raise VaultError(f'{root} is not a 2b vault (no 2b-instructions.md)')
    return root


def option(args, name, default=None):
    """The value after --name in args, or default."""
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default


def positional(args):
    """Arguments that aren't options or option values (options are --name value, flags listed in FLAGS)."""
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a.startswith('--'):
            skip = a not in FLAGS
            continue
        out.append(a)
    return out


FLAGS = {'--dry-run'}


def safe_path(root, rel, allowed=()):
    """Resolve rel against root and refuse anything outside root (or one of the allowed folders)."""
    root = Path(root).resolve()
    p = (root / rel).resolve()
    for base in [root, *[Path(a).resolve() for a in allowed]]:
        if p == base or base in p.parents:
            return p
    raise VaultError(f'refusing a path outside the vault: {rel}')


def framework_dir(root, override=None):
    """The installed framework, or an override (the development repo's framework/ during tests and builds)."""
    return Path(override).resolve() if override else Path(root) / '_2b' / 'framework'


def machine():
    return platform.node() or 'unknown'


def info(root):
    release = None
    man = framework_dir(root) / 'manifest.json'
    if man.is_file():
        try:
            release = json.loads(man.read_text(encoding='utf-8')).get('release')
        except ValueError:
            pass
    return {
        'machine': machine(),
        'python': sys.executable,
        'python-version': platform.python_version(),
        'python-ok': sys.version_info >= MIN_PYTHON,
        'platform': platform.system(),
        'vault': str(root),
        'release': release,
    }


def record_health(root, result):
    """Store one health result under this machine's name in _2b/health.json."""
    import store
    if not isinstance(result, dict):
        raise VaultError('the health result must be a JSON object')
    path = Path(root) / '_2b' / 'health.json'
    name = machine()
    result = dict(result, **{'last-run': datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')})

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.setdefault('machines', {})[name] = result
        return data
    store.update_json(path, apply, default={})
    return {'machine': name, 'file': str(path)}


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in ('info', 'record-health'):
        sys.exit(__doc__)
    try:
        root = root_from_args(argv[1:])
        if argv[0] == 'info':
            emit(info(root))
        result = json.loads(sys.stdin.read() or 'null')
        emit(record_health(root, result))
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main(sys.argv[1:])
