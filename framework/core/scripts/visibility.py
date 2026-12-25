"""Visibility labels: which pages an output's audience may draw on, combining labels, and checking them.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/visibility.py allowed --audience <label> --vault <root> [--keep-unlabelled] <page paths...>
  python -E -P _2b/framework/core/scripts/visibility.py allowed --audience <label> --vault <root> --stdin   (one path per line)
  python -E -P _2b/framework/core/scripts/visibility.py combine <label> [<label> ...]
  python -E -P _2b/framework/core/scripts/visibility.py check <label> --vault <root>

Labels: private, contained:<context id>, shared:<context id>, org; an audience may also be public.
Context IDs come from _2b/config/sources.json. A page's label is its frontmatter visibility field; a page
without one counts as private, unless --keep-unlabelled (Vault Publishing: unlabelled pages follow its own rules).
allowed prints the allowed paths and the held-back paths with the reason; it never prints page content.
See core/ops/visibility.md. Output is JSON on stdout. Exit codes: 0 done, 1 error.
"""
import json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import VaultError, framework_dir, option, positional, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

FLAGS_HERE = {'--keep-unlabelled', '--stdin'}
SCOPED = ('contained', 'shared')


def parse(label):
    """(level, context id or None), or raise VaultError for a malformed label."""
    s = (label or '').strip()
    if s in ('private', 'org', 'public'):
        return s, None
    level, _, ctx = s.partition(':')
    if level in SCOPED and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', ctx):
        return level, ctx
    raise VaultError(f'"{label}" is not a visibility label (private, contained:<id>, shared:<id>, org)')


def allowed(material, audience):
    """May material with this label go into an output for this audience? material None means unlabelled (private)."""
    m = parse(material or 'private')
    a = parse(audience)
    if m[0] == 'public':
        raise VaultError('public is an audience, not a label for material')
    if a[0] == 'private':
        return True
    if a[0] == 'public':
        return False
    if m[0] == 'org':
        return True
    return m == a


def combine(labels):
    """The label of a page drawn from material with these labels (None counts as private)."""
    parsed = {parse(x or 'private') for x in labels}
    if ('public', None) in parsed:
        raise VaultError('public is an audience, not a label for material')
    rest = parsed - {('org', None)}
    if not rest:
        return 'org'
    if len(rest) == 1:
        level, ctx = next(iter(rest))
        return f'{level}:{ctx}' if ctx else level
    return 'private'


def contexts(root, fw):
    """Context IDs from the vault's source registry."""
    p = Path(root) / '_2b' / 'config' / 'sources.json'
    if not p.is_file():
        return set()
    data = json.loads(p.read_text(encoding='utf-8'))
    return {c.get('id') for c in data.get('contexts') or [] if isinstance(c, dict)}


def check(label, known):
    """Errors for a label: malformed, or naming a context the registry doesn't have."""
    try:
        level, ctx = parse(label)
    except VaultError as e:
        return [str(e)]
    if level == 'public':
        return ['public is an audience, not a label for material']
    if ctx and ctx not in known:
        return [f'context "{ctx}" is not in _2b/config/sources.json contexts']
    return []


def page_label(path):
    """The frontmatter visibility of a markdown page, or None."""
    try:
        text = Path(path).read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return None
    m = re.match(r'---\r?\n(.*?)\r?\n---\r?\n', text, re.S)
    if not m:
        return None
    v = re.search(r'(?m)^visibility:[ \t]*(.*?)[ \t]*$', m.group(1))
    return v.group(1).strip('"\'') or None if v else None


def cmd_allowed(root, fw, audience, paths, keep_unlabelled):
    from vault import safe_path
    known = contexts(root, fw)
    errs = check(audience, known) if audience != 'public' else []
    if errs:
        raise VaultError('audience: ' + '; '.join(errs))
    ok, held = [], []
    for rel in paths:
        p = safe_path(root, rel)
        label = page_label(p)
        if label is None and keep_unlabelled:
            ok.append(rel)
            continue
        bad = check(label, known) if label else []
        if bad:
            held.append({'path': rel, 'reason': 'invalid visibility: ' + bad[0]})
        elif allowed(label, audience):
            ok.append(rel)
        else:
            held.append({'path': rel, 'reason': f'visibility {label or "missing (counts as private)"}'})
    return {'audience': audience, 'allowed': ok, 'held-back': held}


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in ('allowed', 'combine', 'check'):
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == 'combine':
            if not rest:
                sys.exit(__doc__)
            emit({'labels': rest, 'combined': combine(rest)})
        root = root_from_args(rest)
        fw = framework_dir(root, option(rest, '--framework'))
        pos = [a for a in positional([a for a in rest if a not in FLAGS_HERE]) if a]
        if cmd == 'check':
            if len(pos) != 1:
                sys.exit(__doc__)
            errs = check(pos[0], contexts(root, fw))
            emit({'label': pos[0], 'errors': errs}, 1 if errs else 0)
        audience = option(rest, '--audience')
        if not audience:
            raise VaultError('--audience <label> is required')
        if '--stdin' in rest:
            pos = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
        emit(cmd_allowed(root, fw, audience, pos, '--keep-unlabelled' in rest))
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
