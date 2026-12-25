"""The source registry (_2b/config/sources.json): list, resolve sets, check, and write the source-status header.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/sources.py list    --vault <root> [--set <id>] [--kind <kind>] [--all]
  python -E -P _2b/framework/core/scripts/sources.py resolve <set id> --vault <root>
  python -E -P _2b/framework/core/scripts/sources.py check   --vault <root>
  python -E -P _2b/framework/core/scripts/sources.py header  --vault <root> < results.json

list     active sources (--all includes retired), optionally one set's or one kind's.
resolve  the active sources of a set, plus problems (unknown or retired IDs in it).
check    what the schema can't: ID format, duplicate IDs, sets naming unknown or retired sources,
         visibility labels naming unknown contexts, reference-type on a source that isn't a reference.
header   reads {"as-of": "<date and time>", "results": [{"id" or "name", "label", "cutoff"?, "detail"?}]}
         and prints the source-status header line (labels: returned, checked and empty, permission denied,
         errored, not connected).
Changes to the registry go through config.py (Operation: config sources). See core/ops/sources.md.
Output is JSON on stdout. Exit codes: 0 done, 1 error or problems found.
"""
import json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import visibility  # noqa: E402
from vault import VaultError, framework_dir, option, positional, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'sources'
LABELS = ['returned', 'checked and empty', 'permission denied', 'errored', 'not connected']
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def registry(root, fw):
    """The registry in effect (schema defaults merged with the vault's file)."""
    import store
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), None)
    return config.merge(config.defaults(schema), config.overrides_of(data))


def active(src):
    return src.get('status', 'active') == 'active'


def by_id(reg):
    return {s.get('id'): s for s in reg.get('sources') or []}


def cmd_list(reg, set_id, kind, include_retired):
    srcs = reg.get('sources') or []
    if set_id:
        if set_id not in (reg.get('sets') or {}):
            raise VaultError(f'no set "{set_id}" in the registry')
        ids = reg['sets'][set_id].get('sources') or []
        idx = by_id(reg)
        srcs = [idx[i] for i in ids if i in idx]
    if kind:
        srcs = [s for s in srcs if s.get('kind') == kind]
    if not include_retired:
        srcs = [s for s in srcs if active(s)]
    return {'sources': srcs}


def cmd_resolve(reg, set_id):
    sets = reg.get('sets') or {}
    if set_id not in sets:
        raise VaultError(f'no set "{set_id}" in the registry')
    idx, out, problems = by_id(reg), [], []
    for i in sets[set_id].get('sources') or []:
        s = idx.get(i)
        if s is None:
            problems.append(f'"{i}" is not a registered source')
        elif not active(s):
            problems.append(f'"{i}" is retired')
        else:
            out.append(s)
    return {'set': set_id, 'sources': out, 'problems': problems}


def cmd_check(reg):
    problems, seen = [], set()
    ctx_ids = set()
    for c in reg.get('contexts') or []:
        cid = c.get('id', '')
        if not ID.fullmatch(cid):
            problems.append(f'context id "{cid}" must be lowercase kebab-case')
        if cid in ctx_ids:
            problems.append(f'context id "{cid}" is used twice')
        ctx_ids.add(cid)
    for s in reg.get('sources') or []:
        sid = s.get('id', '')
        if not ID.fullmatch(sid):
            problems.append(f'source id "{sid}" must be lowercase kebab-case')
        if sid in seen:
            problems.append(f'source id "{sid}" is used twice')
        seen.add(sid)
        if s.get('visibility'):
            problems += [f'source "{sid}": {e}' for e in visibility.check(s['visibility'], ctx_ids)]
        if 'reference-type' in s and s.get('kind') != 'reference':
            problems.append(f'source "{sid}": reference-type is only for kind reference')
    idx = by_id(reg)
    for set_id, st in (reg.get('sets') or {}).items():
        if not ID.fullmatch(set_id):
            problems.append(f'set id "{set_id}" must be lowercase kebab-case')
        for i in st.get('sources') or []:
            if i not in idx:
                problems.append(f'set "{set_id}" names "{i}", which is not a registered source')
            elif not active(idx[i]):
                problems.append(f'set "{set_id}" names "{i}", which is retired')
    return {'problems': problems, 'ok': not problems}


def cmd_header(reg, payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('results'), list):
        raise VaultError('header reads {"as-of": "...", "results": [...]} on stdin')
    idx, parts = by_id(reg), []
    for r in payload['results']:
        label = r.get('label')
        if label not in LABELS:
            raise VaultError(f'"{label}" is not a source-status label ({", ".join(LABELS)})')
        name = r.get('name') or (idx.get(r.get('id')) or {}).get('name') or r.get('id') or '?'
        extra = []
        if r.get('cutoff'):
            extra.append(f'to {r["cutoff"]}')
        if r.get('detail'):
            extra.append(r['detail'])
        parts.append(f'{name} {label}' + (f' ({"; ".join(extra)})' if extra else ''))
    as_of = payload.get('as-of')
    return {'line': f'Sources{f" ({as_of})" if as_of else ""}: ' + ' · '.join(parts)}


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in ('list', 'resolve', 'check', 'header'):
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    try:
        root = root_from_args(rest)
        reg = registry(root, framework_dir(root, option(rest, '--framework')))
        pos = positional([a for a in rest if a != '--all'])
        if cmd == 'list':
            emit(cmd_list(reg, option(rest, '--set'), option(rest, '--kind'), '--all' in rest))
        if cmd == 'resolve' and len(pos) == 1:
            out = cmd_resolve(reg, pos[0])
            emit(out, 1 if out['problems'] else 0)
        if cmd == 'check':
            out = cmd_check(reg)
            emit(out, 0 if out['ok'] else 1)
        if cmd == 'header':
            emit(cmd_header(reg, json.loads(sys.stdin.read() or 'null')))
        sys.exit(__doc__)
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
