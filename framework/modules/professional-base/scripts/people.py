"""People: who an identifier belongs to, two-way relationships, contact dates and the people health check.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/professional-base/scripts/people.py <command> --vault <root>

index                              every person page: identifiers, roles, status and relationships
resolve <identifier>               which page an identifier belongs to (email:x, chat:x, a bare email or value),
                                   whether it is unverified, and whether an email is internal
check                              for health: one-sided relationships, links to missing pages, an identifier on
                                   two pages, unknown roles, role pages (roles.py check), unverified identifiers,
                                   status problems, settings errors
touch <page> <type>                [--date YYYY-MM-DD] writes last-<type> on a person page
link <page> <field> <other>        [--remove] [--dry-run] writes both sides of a relationship:
                                   manager/reports, previous-managers/previous-reports; other fields one side.
                                   --remove moves a manager or report link to the previous- fields on both sides

Person pages are Contacts/*.md (not _Template.md). Settings: _2b/config/professional-base.json.
Any command takes --now D: the date taken as today (tests, catching up).
See modules/professional-base/module.md. Output is JSON on stdout. Exit codes: 0 done, 1 error or problems found.
"""
import json, os, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW_DEFAULT = HERE.parents[2]
sys.path.insert(0, str(FW_DEFAULT / 'core' / 'scripts'))
import config  # noqa: E402
import store  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'professional-base'
FM = re.compile(r'---\r?\n(.*?)\r?\n---\r?\n', re.S)
LINK = re.compile(r'\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]')
TWO_WAY = {'manager': 'reports', 'reports': 'manager',
           'previous-managers': 'previous-reports', 'previous-reports': 'previous-managers',
           'matrix': 'matrix', 'stakeholders': 'stakeholders'}
MUTUAL = ('matrix', 'stakeholders')  # the same field on both sides; one side only when the other has no page
LIST_FIELDS = ['ids', 'ids-unverified', 'roles', 'time-off', 'previous-managers', 'reports', 'previous-reports',
               'matrix', 'teams', 'projects', 'stakeholders']
LINK_FIELDS = ['manager', 'previous-managers', 'reports', 'previous-reports', 'matrix', 'stakeholders']  # teams and projects hold IDs, not pages
FLAGS = {'--remove', '--dry-run'}
SAFE = re.compile(r'[A-Za-z0-9_.:@/+-]+')  # written without quotes


# ---------- frontmatter ----------

def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
        if v[0] == '"':
            try:
                return json.loads(v)
            except ValueError:
                pass
        return v[1:-1]
    return v


def value(v):
    """A frontmatter value: a quoted or bare scalar, a single [[link]], or an inline [a, "[[b]]"] list."""
    v = v.strip()
    q = re.match(r'("(?:[^"\\]|\\.)*"|\'[^\']*\')\s*(#.*)?$', v)
    if q:
        return unquote(q[1])
    v = re.sub(r'\s+#.*$', '', v)
    if v == '':
        return None
    if v.startswith('[') and v.endswith(']') and not re.fullmatch(r'\[\[[^\]]*\]\]', v):
        inner = v[1:-1]
        items = re.findall(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'|\[\[[^\]]*\]\]|[^,]+', inner)
        return [unquote(x) for x in items if x.strip() and x.strip() != ',']
    return unquote(v)


def frontmatter(text):
    m = FM.match(text)
    out, key = {}, None
    if not m:
        return None
    for line in m[1].splitlines():
        item = re.match(r'\s+-\s+(.*)$|-\s+(.*)$', line)
        if item and key and (out.get(key) is None or isinstance(out[key], list)):
            out[key] = (out[key] or []) + [unquote(item[1] or item[2])]
            continue
        kv = re.match(r'([A-Za-z0-9_-]+):\s*(.*)$', line)
        if kv:
            key = kv[1]
            out[key] = value(kv[2])
    return out


def dump_value(v):
    if isinstance(v, list):
        return '[' + ', '.join(x if isinstance(x, str) and SAFE.fullmatch(x) and not x.startswith(('-', ':'))
                               else json.dumps(x, ensure_ascii=False) for x in v) + ']'
    if v is None:
        return ''
    s = str(v)
    if SAFE.fullmatch(s) and not s.startswith(('-', ':')):
        return s
    return json.dumps(s, ensure_ascii=False)


def set_fields(path, fields):
    """Replace or add top-level frontmatter keys (a key's block-list lines are replaced with it)."""
    text = read_raw(path)
    m = FM.match(text)
    if not m:
        raise VaultError(f'{path} has no frontmatter')
    nl = '\r\n' if '\r\n' in m[0] else '\n'
    lines = m[1].splitlines()
    for k, v in fields.items():
        new = f'{k}: {dump_value(v)}'.rstrip()
        for i, line in enumerate(lines):
            if re.match(rf'{re.escape(k)}:(\s|$)', line):
                j = i + 1
                while j < len(lines) and re.match(r'\s*-\s', lines[j]):
                    j += 1
                lines[i:j] = [new]
                break
        else:
            lines.append(new)
    write_text(path, '---' + nl + nl.join(lines) + nl + '---' + nl + text[m.end():])


def read_raw(path):
    """A file's text with its line endings as they are (retried while the file is briefly held)."""
    return store.read_text(path)


def write_text(path, text):
    p = Path(path)
    tmp = p.with_name(p.name + f'.{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    store.replace_file(tmp, p)
    store.drop_placeholders(p)


# ---------- people ----------

def link_name(v):
    """The page name a [[link]], a path or a plain name points to."""
    m = LINK.search(str(v))
    name = m[1] if m else str(v)
    return Path(name.strip()).name.removesuffix('.md')


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def people(root):
    out = {}
    for p in sorted((Path(root) / 'Contacts').glob('*.md')):
        if p.name.startswith('_'):
            continue
        fm = frontmatter(store.read_text(p, None)) or {}
        out[p.stem] = {'path': p, 'fm': fm}
    return out


def settings(root, fw):
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), default={}) or {}
    return config.merge(config.defaults(schema), config.overrides_of(data)), config.validate(config.overrides_of(data), schema)


def ident(s):
    """(kind, value) for 'kind:value', a bare email, or a bare value (kind None)."""
    s = str(s).strip()
    m = re.match(r'([a-z][a-z0-9-]*):(.+)$', s)
    if m and '@' not in m[1]:
        return m[1], m[2].strip().lower()
    if '@' in s:
        return 'email', s.lower()
    return None, s.lower()


def person_summary(name, rec):
    fm = rec['fm']
    out = {'page': name, 'ids': as_list(fm.get('ids')), 'ids-unverified': as_list(fm.get('ids-unverified')),
           'roles': as_list(fm.get('roles')), 'status': fm.get('person-status') or 'active'}
    if str(fm.get('self')).lower() == 'true':
        out['self'] = True
    for f in LINK_FIELDS:
        vals = [link_name(x) for x in as_list(fm.get(f))]
        if vals:
            out[f] = vals[0] if f == 'manager' else vals
    for k, v in fm.items():
        if k.startswith('last-') and v:
            out[k] = v
    return out


def cmd_index(root):
    return {'people': [person_summary(n, r) for n, r in people(root).items()]}


def cmd_resolve(root, fw, s):
    kind, val = ident(s)
    cfg, _ = settings(root, fw)
    matches = []
    for name, rec in people(root).items():
        for field, verified in (('ids', True), ('ids-unverified', False)):
            for x in as_list(rec['fm'].get(field)):
                k, v = ident(x)
                if v == val and (kind is None or k == kind):
                    matches.append({'page': name, 'id': f'{k}:{v}' if k else v, 'verified': verified})
    out = {'identifier': s, 'matches': matches}
    if kind == 'email':
        domains = [d.lower().lstrip('@') for d in cfg['organization']['internal-domains']]
        out['internal'] = val.rsplit('@', 1)[-1] in domains if domains else None
    return out


def page_names(root):
    names = set()
    for p in Path(root).rglob('*.md'):
        parts = p.relative_to(root).parts
        if parts[0] in ('_2b', '.obsidian', '.git', '.trash'):
            continue
        names.add(p.stem)
    return names


def cmd_check(root, fw):
    ppl = people(root)
    cfg, errs = settings(root, fw)
    problems = [{'kind': 'settings', 'detail': e} for e in errs]
    existing = page_names(root)
    role_ids = {r['id'] for r in cfg['roles']}
    owners, selves, unverified = {}, [], []
    for name, rec in ppl.items():
        fm = rec['fm']
        if str(fm.get('self')).lower() == 'true':
            selves.append(name)
        for x in as_list(fm.get('ids')):
            k, v = ident(x)
            owners.setdefault(f'{k}:{v}' if k else v, []).append(name)
        for x in as_list(fm.get('ids-unverified')):
            unverified.append({'page': name, 'id': x})
        for r in as_list(fm.get('roles')):
            if r not in role_ids:
                problems.append({'kind': 'unknown-role', 'page': name, 'role': r})
        for f in LINK_FIELDS:
            for other in [link_name(x) for x in as_list(fm.get(f))]:
                if other not in existing:
                    problems.append({'kind': 'missing-page', 'page': name, 'field': f, 'target': other})
                elif f in TWO_WAY and other in ppl:
                    back = [link_name(x) for x in as_list(ppl[other]['fm'].get(TWO_WAY[f]))]
                    if name not in back:
                        problems.append({'kind': 'one-sided', 'page': name, 'field': f, 'target': other,
                                         'fix': f'link "{name}" {f} "{other}"'})
        status = fm.get('person-status') or 'active'
        if status not in ('active', 'former'):
            problems.append({'kind': 'status', 'page': name, 'detail': f'person-status "{status}" is not active or former'})
        if status == 'former' and not fm.get('departed'):
            problems.append({'kind': 'status', 'page': name, 'detail': 'former without a departed date'})
        if status == 'active' and fm.get('departed'):
            problems.append({'kind': 'status', 'page': name, 'detail': 'departed is set but person-status is active'})
    for i, names in owners.items():
        if len(names) > 1:
            problems.append({'kind': 'duplicate-id', 'id': i, 'pages': names})
    if len(selves) > 1:
        problems.append({'kind': 'self', 'detail': 'more than one page has self: true', 'pages': selves})
    sys.path.insert(0, str(HERE))
    import roles  # role pages: missing, empty, unregistered references, lines the format doesn't read
    problems += roles.cmd_check(root, fw)['problems']
    return {'ok': not problems, 'people': len(ppl), 'problems': problems, 'unverified': unverified}


def need(ppl, name):
    if name not in ppl:
        raise VaultError(f'no person page Contacts/{name}.md')
    return ppl[name]


def cmd_touch(root, page, kind, day):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', kind or ''):
        raise VaultError('the type is a lowercase word such as 1on1 or feedback')
    date.fromisoformat(day)
    rec = need(people(root), link_name(page))
    with store.lock(rec['path'].with_name(rec['path'].name + '.lock')):
        set_fields(rec['path'], {f'last-{kind}': day})
    return {'page': rec['path'].stem, 'field': f'last-{kind}', 'value': day}


def cmd_link(root, page, field, other, remove, dry):
    ppl = people(root)
    a, b = link_name(page), link_name(other)
    if field not in LINK_FIELDS:
        raise VaultError(f'field must be one of {", ".join(LINK_FIELDS)}')
    if a == b:
        raise VaultError('a page cannot link to itself')
    if remove and field not in ('manager', 'reports'):
        raise VaultError('--remove works on manager or reports links')
    pa = need(ppl, a)
    pb = need(ppl, b) if field in TWO_WAY and field not in MUTUAL else ppl.get(b)
    changes = {}

    def cur(name, f):
        if name in changes and f in changes[name]:
            return changes[name][f]
        return as_list(ppl[name]['fm'].get(f)) if name in ppl else []

    def put(name, f, vals):
        changes.setdefault(name, {})[f] = vals

    def add(name, f, target):
        vals = cur(name, f)
        if target not in [link_name(x) for x in vals]:
            put(name, f, vals + [f'[[{target}]]'])

    def drop(name, f, target):
        vals = cur(name, f)
        kept = [x for x in vals if link_name(x) != target]
        if len(kept) != len(vals):
            put(name, f, kept)

    def set_manager(person, mgr):
        old = [link_name(x) for x in cur(person, 'manager')]
        for o in old:
            if o != mgr:
                add(person, 'previous-managers', o)
                if o in ppl:
                    drop(o, 'reports', person)
                    add(o, 'previous-reports', person)
        put(person, 'manager', f'[[{mgr}]]')
        drop(person, 'previous-managers', mgr)
        add(mgr, 'reports', person)
        drop(mgr, 'previous-reports', person)

    def end_manager(person, mgr):
        if mgr in [link_name(x) for x in cur(person, 'manager')]:
            put(person, 'manager', None)
        add(person, 'previous-managers', mgr)
        drop(mgr, 'reports', person)
        add(mgr, 'previous-reports', person)

    if field == 'manager':
        (end_manager if remove else set_manager)(a, b)
    elif field == 'reports':
        (end_manager if remove else set_manager)(b, a)
    elif field in TWO_WAY:
        add(a, field, b)
        if pb:
            add(b, TWO_WAY[field], a)
    else:
        add(a, field, b)
    out = {'changes': [{'page': n, 'fields': f} for n, f in changes.items()], 'dry-run': dry}
    if not pb and (field not in TWO_WAY or field in MUTUAL):
        out['note'] = f'{b} has no person page; linked one side only'
    if not dry:
        for n, f in changes.items():
            path = ppl[n]['path']
            with store.lock(path.with_name(path.name + '.lock')):
                set_fields(path, f)
    return out


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    cmds = ('index', 'resolve', 'check', 'touch', 'link')
    if not argv or argv[0] not in cmds:
        sys.exit(__doc__)
    try:
        args = argv[1:]
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        cmd = argv[0]
        if cmd == 'index':
            emit(cmd_index(root))
        if cmd == 'check':
            out = cmd_check(root, fw)
            emit(out, 0 if out['ok'] else 1)
        if cmd == 'resolve':
            if len(pos) != 1:
                raise VaultError('resolve needs one identifier')
            emit(cmd_resolve(root, fw, pos[0]))
        if cmd == 'touch':
            if len(pos) != 2:
                raise VaultError('touch needs <page> <type>')
            emit(cmd_touch(root, pos[0], pos[1], option(args, '--date') or option(args, '--now') or date.today().isoformat()))
        if len(pos) != 3:
            raise VaultError('link needs <page> <field> <other page>')
        emit(cmd_link(root, pos[0], pos[1], pos[2], '--remove' in args, '--dry-run' in args))
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


def positional_args(args):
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


if __name__ == '__main__':
    main(sys.argv[1:])
