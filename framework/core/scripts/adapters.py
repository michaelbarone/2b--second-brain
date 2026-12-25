"""Command adapters: per-agent command files generated from each enabled operation's commands frontmatter.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/adapters.py plan  --vault <root>
  python -E -P _2b/framework/core/scripts/adapters.py write --vault <root> [--include-edited]
  python -E -P _2b/framework/core/scripts/adapters.py check --vault <root>

plan   what write would do: files to add, update or remove; marked files someone edited; unmarked files
       at a target path (never touched).
write  applies the plan (edited files only with --include-edited, after the user's yes) and records the
       outcome in _2b/lock.json under standard-files.command-adapters.
check  drift for health: missing, out of date, edited, extra or conflicting files. Exit code 1 on drift.

Reads command-adapters (on or off) and command-adapter-agents (claude-code, codex) from ## Vault config in
2b-instructions.md; agents default to those whose pointer file the vault has (CLAUDE.md, AGENTS.md).
Every generated file carries a 2b-generated marker with a hash of its content: a marked file whose content
no longer matches its hash was edited by hand. See core/ops/standard-files.md (Apply kind generated).
Output is JSON on stdout. Exit codes: 0 done, 1 error or drift.
"""
import hashlib, json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import store  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

AGENTS = {
    'claude-code': {'pointer': 'CLAUDE.md', 'dir': '.claude/skills'},
    'codex': {'pointer': 'AGENTS.md', 'dir': '.agents/skills'},
}
PREFIX = '2b-'
MARK = re.compile(r'^(?:# )?2b-generated: adapter release=(\S+) sha=([0-9a-f]{12})$', re.M)
FM = re.compile(r'\A---\n(.*?)\n---\n', re.S)


def vault_config(root):
    """key: value lines of ## Vault config in 2b-instructions.md."""
    text = (Path(root) / '2b-instructions.md').read_text(encoding='utf-8')
    m = re.search(r'^## Vault config\s*$(.*?)(?=^## |\Z)', text, re.M | re.S)
    out = {}
    for line in (m[1] if m else '').splitlines():
        kv = re.match(r'\s*-\s*([A-Za-z0-9-]+):\s*(.*?)\s*$', line)
        if kv:
            out[kv[1]] = kv[2]
    return out


def settings(root):
    cfg = vault_config(root)
    on = cfg.get('command-adapters', '').lower()
    agents = [a.strip() for a in cfg['command-adapter-agents'].split(',') if a.strip()] if cfg.get('command-adapter-agents') \
        else [a for a, spec in AGENTS.items() if (Path(root) / spec['pointer']).is_file()]
    unknown = [a for a in agents if a not in AGENTS]
    if unknown:
        raise VaultError(f'command-adapter-agents names unknown agents {unknown} (known: {", ".join(AGENTS)})')
    if on not in ('', 'on', 'off'):
        raise VaultError('command-adapters is on or off')
    return {'on': on == 'on', 'set': on != '', 'agents': agents}


def commands_in(path):
    """The commands frontmatter list of one framework file (one JSON object per line)."""
    m = FM.match(Path(path).read_text(encoding='utf-8'))
    if not m:
        return []
    out, inside = [], False
    for line in m[1].split('\n'):
        if re.match(r'commands:\s*$', line):
            inside = True
            continue
        if inside and line.startswith('  - {'):
            out.append(json.loads(line[4:]))
            continue
        inside = False
    return out


def operations(root, fw):
    """Commands of core and of every enabled module, from the installed release."""
    lock = store.read_json(Path(root) / '_2b' / 'lock.json', {}) or {}
    files = sorted((fw / 'core' / 'ops').glob('*.md')) + sorted((fw / 'core' / 'lifecycle').glob('*.md'))
    for slug in lock.get('enabled') or []:
        d = fw / 'modules' / slug
        files += [d / 'module.md'] + sorted((d / 'ops').glob('*.md'))
    ops = {}
    for f in files:
        if f.is_file():
            for c in commands_in(f):
                ops.setdefault(c['name'], dict(c, file=f.relative_to(fw).as_posix()))
    return ops


def release(fw):
    man = store.read_json(fw / 'manifest.json', {}) or {}
    return man.get('release', 'unknown')


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]


def with_mark(text, rel, yaml=False):
    """Insert the marker (with the hash of the unmarked text) as the last frontmatter line, or first YAML line."""
    mark = f'2b-generated: adapter release={rel} sha={sha(text)}'
    if yaml:
        return f'# {mark}\n{text}'
    return text.replace('\n---\n', f'\n{mark}\n---\n', 1)


def unmarked(text):
    return re.sub(r'^(?:# )?2b-generated: adapter[^\n]*\n', '', text, count=1, flags=re.M)


def q(s):
    return json.dumps(s, ensure_ascii=False)


def skill(agent, c):
    op, args = c['name'], c.get('args') or ''
    name, desc = PREFIX + op, q(f'2b vault: {c["description"]}. Runs Operation: {op}.')
    if agent == 'claude-code':
        lines = ['---', f'name: {name}', f'description: {desc}']
        if args:
            lines.append(f'argument-hint: {q(args)}')
        lines += ['disable-model-invocation: true', '---', '',
                  f'Run the 2b operation `{c["name"]}` in this vault. If `2b-instructions.md` hasn\'t been read in full this session, read it first.',
                  f'Then follow `Operation: {c["name"]} $ARGUMENTS` exactly as its file (`{c["file"]}`, under `_2b/framework/`) says.', '']
    else:
        lines = ['---', f'name: {name}', f'description: {desc}', '---', '',
                 f'Run the 2b operation `{c["name"]}` in this vault. If `2b-instructions.md` hasn\'t been read in full this session, read it first.',
                 f'Then follow `Operation: {c["name"]}` with whatever the user wrote after the skill name' + (f' ({args})' if args else '') +
                 f', exactly as its file (`{c["file"]}`, under `_2b/framework/`) says.', '']
    return '\n'.join(lines)


def desired(root, fw):
    st, rel = settings(root), release(fw)
    out = {}
    if not st['on']:
        return st, out
    for c in operations(root, fw).values():
        for agent in st['agents']:
            base = f'{AGENTS[agent]["dir"]}/{PREFIX}{c["name"]}'
            out[f'{base}/SKILL.md'] = with_mark(skill(agent, c), rel)
            if agent == 'codex':
                out[f'{base}/agents/openai.yaml'] = with_mark('policy:\n  allow_implicit_invocation: false\n', rel, yaml=True)
    return st, out


def existing(root):
    """Files under every agent's skills folder in a 2b- skill directory."""
    found = {}
    for spec in AGENTS.values():
        d = Path(root) / spec['dir']
        for p in sorted(d.glob(f'{PREFIX}*/**/*')) if d.is_dir() else []:
            if p.is_file():
                found[p.relative_to(root).as_posix()] = p.read_text(encoding='utf-8', errors='replace')
    return found


def plan(root, fw):
    st, want = desired(root, fw)
    have = existing(root)
    out = {'settings': st, 'add': [], 'update': [], 'remove': [], 'edited': [], 'conflict': [], 'unchanged': 0}
    for path, text in want.items():
        cur = have.get(path)
        if cur is None:
            out['add'].append(path)
        elif not MARK.search(cur):
            out['conflict'].append(path)
        elif cur == text:
            out['unchanged'] += 1
        elif sha(unmarked(cur)) != MARK.search(cur)[2]:
            out['edited'].append(path)
        else:
            out['update'].append(path)
    for path, cur in have.items():
        if path not in want and MARK.search(cur):
            (out['edited'] if sha(unmarked(cur)) != MARK.search(cur)[2] else out['remove']).append(path)
    if not st['set']:
        out['note'] = 'command-adapters is not set in ## Vault config, so none are generated (on by default for the professional recipe; asked at setup elsewhere)'
    return out, want


def remove_file(root, rel):
    p = Path(root) / rel
    p.unlink(missing_ok=True)
    stop = Path(root)
    d = p.parent
    while d != stop and d.is_dir() and not any(d.iterdir()) and d.name not in ('skills', '.claude', '.agents'):
        d.rmdir()
        d = d.parent


def write(root, fw, include_edited):
    out, want = plan(root, fw)
    done = {'written': [], 'removed': [], 'kept-edited': [], 'conflict': out['conflict']}
    for path in out['add'] + out['update'] + (out['edited'] if include_edited else []):
        if path in want:
            p = Path(root) / path
            p.parent.mkdir(parents=True, exist_ok=True)
            store.write_text(p, want[path])
            done['written'].append(path)
        else:
            remove_file(root, path)
            done['removed'].append(path)
    for path in out['remove']:
        remove_file(root, path)
        done['removed'].append(path)
    if not include_edited:
        done['kept-edited'] = out['edited']
    st = out['settings']

    def rec(lock):
        lock = lock if isinstance(lock, dict) else {}
        lock.setdefault('standard-files', {})['command-adapters'] = {
            'version': release(fw), 'decision': 'generated' if st['on'] else 'off', 'agents': st['agents'] if st['on'] else [],
            'files': len(want)}
        return lock
    if (Path(root) / '_2b' / 'lock.json').is_file():
        store.update_json(Path(root) / '_2b' / 'lock.json', rec, default={})
    return done


def check(root, fw):
    out, _ = plan(root, fw)
    drift = {'missing': out['add'], 'out-of-date': out['update'], 'extra': out['remove'], 'edited': out['edited'], 'conflict': out['conflict']}
    n = sum(len(v) for v in drift.values())
    return {'settings': out['settings'], 'drift': drift, 'ok': n == 0, 'unchanged': out['unchanged'], **({'note': out['note']} if 'note' in out else {})}


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in ('plan', 'write', 'check'):
        sys.exit(__doc__)
    try:
        root = root_from_args(argv[1:])
        fw = framework_dir(root, option(argv[1:], '--framework'))
        if argv[0] == 'plan':
            emit(plan(root, fw)[0])
        if argv[0] == 'write':
            emit(write(root, fw, '--include-edited' in argv))
        out = check(root, fw)
        emit(out, 0 if out['ok'] else 1)
    except (VaultError, ValueError, store.LockTimeout, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
