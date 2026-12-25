"""Self-test for core/scripts: builds a temporary vault and framework, runs each script as an agent would.

Usage: python -E -P core/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, subprocess, sys, tempfile
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = {
    'type': 'object',
    'title': 'Test module settings',
    'config-version': 2,
    'additionalProperties': False,
    'properties': {
        'prep-time': {'type': 'string', 'default': '08:00', 'description': 'When morning prep runs'},
        'gap-days': {'type': 'integer', 'minimum': 1, 'maximum': 60, 'default': 10, 'description': 'Days before a gap is flagged'},
        'mode': {'type': 'string', 'enum': ['quiet', 'full'], 'default': 'quiet', 'description': 'Report detail'},
        'series': {'type': 'array', 'default': [], 'description': 'Meeting series',
                   'items': {'type': 'object', 'required': ['name'], 'properties': {
                       'name': {'type': 'string'}, 'weekly': {'type': 'boolean', 'default': True}}}},
    },
    'migrations': [{'to': 2, 'rename': {'gap': 'gap-days'}, 'remove': ['old-flag']}],
}

failures = []


def check(name, cond, detail=''):
    if not cond:
        failures.append(f'{name}: {detail}')


def run(script, *args, stdin=None):
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(HERE / script), *args],
                       capture_output=True, text=True, input=stdin, encoding='utf-8')
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        out = r.stdout
    return r.returncode, out, r.stderr


def main():
    with tempfile.TemporaryDirectory() as tmp:
        vault, fw = Path(tmp) / 'vault', Path(tmp) / 'fw'
        (vault / '_2b').mkdir(parents=True)
        (vault / '2b-instructions.md').write_text('# test\n', encoding='utf-8')
        (fw / 'modules' / 'demo').mkdir(parents=True)
        (fw / 'modules' / 'demo' / 'config.schema.json').write_text(json.dumps(SCHEMA), encoding='utf-8')
        cfg = vault / '_2b' / 'config' / 'demo.json'
        v = ['--vault', str(vault), '--framework', str(fw)]

        code, out, _ = run('config.py', 'check-schema', str(fw / 'modules' / 'demo' / 'config.schema.json'))
        check('check-schema ok', code == 0 and out['errors'] == [], out)
        bad = Path(tmp) / 'bad.json'
        bad.write_text(json.dumps({'type': 'object', 'properties': {'x': {'type': 'string', 'pattern': 'a', 'default': 3}}}), encoding='utf-8')
        code, out, _ = run('config.py', 'check-schema', str(bad))
        check('check-schema catches keyword and default', code == 1 and len(out['errors']) == 2, out)

        code, out, _ = run('config.py', 'show', 'demo', *v)
        rows = {r['path']: r for r in out['settings']}
        check('show defaults', code == 0 and rows['gap-days']['value'] == 10 and rows['gap-days']['set-by'] == 'default', out)
        check('show without a file', not out['file-exists'] and not cfg.exists(), out)

        code, out, _ = run('config.py', 'set', 'demo', 'gap-days', '14', '--dry-run', *v)
        check('dry run reads back', code == 0 and out['before'] == 10 and out['after'] == 14 and not cfg.exists(), out)
        code, out, _ = run('config.py', 'set', 'demo', 'gap-days', '14', *v)
        data = json.loads(cfg.read_text(encoding='utf-8'))
        check('set writes overrides only', code == 0 and data == {'config-version': 2, 'gap-days': 14}, data)

        code, out, _ = run('config.py', 'set', 'demo', 'mode', 'quiet', *v)
        check('set to the default writes nothing, and says so', code == 0 and 'mode' not in json.loads(cfg.read_text(encoding='utf-8'))
              and out['written'] is False and 'nothing to write' in out.get('note', ''), out)
        code, out, _ = run('store.py')
        check('store.py run on its own prints its text', code == 2 and 'never run on its own' in str(out), out)
        code, out, _ = run('self_test.py', '--help')
        check('a self-test prints its usage for --help instead of running', code == 0 and 'Self-test for core/scripts' in str(out), out)
        code, out, _ = run('config.py', 'set', 'demo', 'gap-days', '14', '--dryrun', *v)
        check('an unknown option is refused before anything runs', code == 2 and 'unknown option --dryrun' in out['error'], out)
        code, out, _ = run('schedule.py', '--help')
        check('--help prints the usage', code == 0 and 'add-trigger' in str(out), out)
        code, out, _ = run('config.py', 'set', 'demo', 'gap-days', '0', *v)
        check('set refuses below minimum', code == 1 and json.loads(cfg.read_text(encoding='utf-8'))['gap-days'] == 14, out)
        code, out, _ = run('config.py', 'set', 'demo', 'mode', 'loud', *v)
        check('set refuses a value outside enum', code == 1, out)
        code, out, _ = run('config.py', 'set', 'demo', 'typo', '1', *v)
        check('set refuses an unknown setting', code == 1, out)
        code, out, _ = run('config.py', 'set', 'demo', 'config-version', '9', *v)
        check('config-version only by migrate', code == 1, out)

        code, out, _ = run('config.py', 'set', 'demo', 'series.0', '{"name": "Weekly 1:1"}', *v)
        check('append to a list', code == 0 and out['after'] == {'name': 'Weekly 1:1'}, out)
        code, out, _ = run('config.py', 'set', 'demo', 'series.0.weekly', 'false', *v)
        code2, got, _ = run('config.py', 'get', 'demo', 'series', *v)
        check('set inside a list item', code == 0 and got['value'] == [{'name': 'Weekly 1:1', 'weekly': False}], got)
        code, out, _ = run('config.py', 'set', 'demo', 'series.1', '{"weekly": true}', *v)
        check('list item must keep required keys', code == 1, out)

        code, out, _ = run('config.py', 'unset', 'demo', 'gap-days', *v)
        data = json.loads(cfg.read_text(encoding='utf-8'))
        check('unset returns to default', code == 0 and out['after'] == 10 and 'gap-days' not in data, data)
        code, out, _ = run('config.py', 'unset', 'demo', 'gap-days', *v)
        check('unset of a default says so', code == 1, out)

        code, out, _ = run('config.py', 'validate', 'all', *v)
        check('validate ok', code == 0 and out['files'][0]['status'] == 'ok', out)
        (vault / '_2b' / 'config' / 'stray.json').write_text('{}', encoding='utf-8')
        cfg.write_text(json.dumps({'config-version': 1, 'gap': 20, 'old-flag': True}), encoding='utf-8')
        code, out, _ = run('config.py', 'validate', *v)
        status = {r['name']: r['status'] for r in out['files']}
        check('validate flags invalid and unclaimed', code == 1 and status == {'demo': 'invalid', 'stray': 'unclaimed'}, out)

        code, out, _ = run('config.py', 'migrate', 'demo', '--dry-run', *v)
        check('migrate dry run', code == 0 and out['after'] == {'gap-days': 20} and not out['written'], out)
        code, out, _ = run('config.py', 'migrate', 'demo', *v)
        data = json.loads(cfg.read_text(encoding='utf-8'))
        check('migrate renames and removes', code == 0 and data == {'config-version': 2, 'gap-days': 20}, data)
        code, out, _ = run('config.py', 'migrate', 'demo', *v)
        check('migrate is safe to run again', code == 0 and 'already' in out.get('note', ''), out)

        code, out, _ = run('config.py', 'show', '../escape', *v)
        check('refuses a path-like name', code == 1, out)
        code, out, _ = run('config.py', 'show', 'demo', '--vault', str(Path(tmp)))
        check('refuses a folder that is not a vault', code == 1, out)

        code, out, _ = run('vault.py', 'info', '--vault', str(vault))
        check('info', code == 0 and out['python-ok'] and out['machine'], out)
        code, out, _ = run('vault.py', 'record-health', '--vault', str(vault), stdin='{"python-command": "python", "checks": []}')
        health = json.loads((vault / '_2b' / 'health.json').read_text(encoding='utf-8'))
        mine = health['machines'].get(out['machine'], {}) if code == 0 else {}
        check('record-health', mine.get('python-command') == 'python' and 'last-run' in mine, health)
        check('no lock left behind', not list((vault / '_2b').rglob('*.lock')), list((vault / '_2b').rglob('*.lock')))

        sys.path.insert(0, str(HERE))
        import vault as vmod
        try:
            vmod.safe_path(vault, '../outside')
            check('safe_path refuses outside', False, 'no error')
        except vmod.VaultError:
            pass
        check('safe_path allows inside', vmod.safe_path(vault, 'Work/x.md') == (vault / 'Work' / 'x.md').resolve())

        # source registry
        (fw / 'core' / 'config').mkdir(parents=True)
        real = HERE.parent / 'config' / 'sources.schema.json'
        (fw / 'core' / 'config' / 'sources.schema.json').write_bytes(real.read_bytes())
        code, out, _ = run('config.py', 'check-schema', str(real))
        check('sources schema', code == 0, out)
        code, out, _ = run('sources.py', 'list', *v)
        check('empty registry', code == 0 and out['sources'] == [], out)
        for path, val in [('contexts.0', '{"id": "leads", "kind": "group", "name": "Leads"}'),
                          ('sources.0', '{"id": "leads-chat", "kind": "chat-channel", "name": "Leads chat", "visibility": "contained:leads"}'),
                          ('sources.1', '{"id": "old-doc", "kind": "shared-doc", "name": "Old doc", "status": "retired"}'),
                          ('sets.weekly', '{"sources": ["leads-chat", "old-doc"]}')]:
            code, out, _ = run('config.py', 'set', 'sources', path, val, *v)
            check(f'registry set {path}', code == 0, out)
        code, out, _ = run('sources.py', 'list', *v)
        check('list skips retired', [s['id'] for s in out['sources']] == ['leads-chat'], out)
        code, out, _ = run('sources.py', 'list', '--all', '--kind', 'shared-doc', *v)
        check('list --all --kind', [s['id'] for s in out['sources']] == ['old-doc'], out)
        code, out, _ = run('sources.py', 'resolve', 'weekly', *v)
        check('resolve flags retired', code == 1 and [s['id'] for s in out['sources']] == ['leads-chat'] and len(out['problems']) == 1, out)
        code, out, _ = run('sources.py', 'check', *v)
        check('check flags the retired source in a set', code == 1 and len(out['problems']) == 1, out)
        code, out, _ = run('config.py', 'set', 'sources', 'sources.0.visibility', 'shared:nobody', *v)
        code, out, _ = run('sources.py', 'check', *v)
        check('check flags an unknown context', any('nobody' in p for p in out['problems']), out)
        run('config.py', 'set', 'sources', 'sources.0.visibility', 'contained:leads', *v)
        code, out, _ = run('sources.py', 'header', *v, stdin=json.dumps({'as-of': '2026-12-20 09:00', 'results': [
            {'id': 'leads-chat', 'label': 'returned', 'cutoff': '2026-12-20 08:55'}, {'name': 'Calendar', 'label': 'not connected'}]}))
        check('header', code == 0 and out['line'] == 'Sources (2026-12-20 09:00): Leads chat returned (to 2026-12-20 08:55) · Calendar not connected', out)
        code, out, _ = run('sources.py', 'header', *v, stdin='{"results": [{"name": "X", "label": "fine"}]}')
        check('header refuses an unknown label', code == 1, out)

        # visibility
        for labels, want in [(['org', 'org'], 'org'), (['org', 'shared:leads'], 'shared:leads'),
                             (['shared:a', 'shared:b'], 'private'), (['contained:leads', 'org', 'contained:leads'], 'contained:leads'),
                             (['private', 'org'], 'private')]:
            code, out, _ = run('visibility.py', 'combine', *labels)
            check(f'combine {labels}', code == 0 and out['combined'] == want, out)
        code, out, _ = run('visibility.py', 'check', 'contained:leads', *v)
        check('check known context', code == 0, out)
        code, out, _ = run('visibility.py', 'check', 'shared:Bad Name', *v)
        check('check malformed label', code == 1, out)
        pages = {'org.md': 'org', 'leads.md': 'contained:leads', 'priv.md': 'private', 'other.md': 'shared:other', 'bare.md': None}
        for name, label in pages.items():
            fmt = f'---\ntype: output\nvisibility: {label}\n---\n\nbody\n' if label else '---\ntype: output\n---\n\nbody\n'
            (vault / name).write_text(fmt, encoding='utf-8')
        names = list(pages)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'contained:leads', *v, *names)
        check('allowed for a group', code == 0 and sorted(out['allowed']) == ['leads.md', 'org.md'], out)
        check('held back says why, not what', all(set(h) == {'path', 'reason'} for h in out['held-back']) and len(out['held-back']) == 3, out)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'private', *v, *names)
        check('private sees everything valid', sorted(out['allowed']) == ['bare.md', 'leads.md', 'org.md', 'priv.md'], out)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'org', *v, *names)
        check('org sees org only', out['allowed'] == ['org.md'], out)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'public', '--keep-unlabelled', *v, *names)
        check('public export keeps only unlabelled', out['allowed'] == ['bare.md'], out)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'org', '--stdin', *v, stdin='org.md\npriv.md\n')
        check('allowed from stdin', out['allowed'] == ['org.md'], out)
        code, out, _ = run('visibility.py', 'allowed', '--audience', 'org', *v, '../outside.md')
        check('allowed refuses a path outside the vault', code == 1, out)

        schedule_tests(vault, fw, v)
        adapter_tests(vault, fw, v)
        store_tests(vault, Path(tmp))


def schedule_tests(vault, fw, v):
    from datetime import datetime as _dt, timedelta as _td
    real = HERE.parent / 'config' / 'schedule.schema.json'
    (fw / 'core' / 'config' / 'schedule.schema.json').write_bytes(real.read_bytes())
    code, out, _ = run('config.py', 'check-schema', str(real))
    check('schedule schema', code == 0, out)
    routines = vault / 'Routines'
    routines.mkdir()
    (routines / 'Morning prep.md').write_text(
        '---\ntype: routine\noperation: plan-day\nat: ["07:30"]\ndays: [mon, tue, wed, thu, fri]\nstatus: active\n---\n\n# Morning prep\n',
        encoding='utf-8')
    (routines / 'Weekly lint.md').write_text('---\ntype: routine\noperation: lint\nevery: 1w\n---\n', encoding='utf-8')
    (routines / 'Broken.md').write_text('---\noperation: review\nevery: soon\n---\n', encoding='utf-8')
    (routines / 'Watchlists.md').write_text(
        '---\ntype: routine\n---\n\n# Watchlists\n\n| Playlist | URL | Cadence | Status | Last checked | Notes |\n'
        '|---|---|---|---|---|---|\n| Talks | u | weekly | active | 2026-12-01 | |\n| Old | u | daily | paused | 2026-01-01 | |\n'
        '| Recent | u | every 30 days | active | 2026-12-15 | |\n', encoding='utf-8')

    def sched(*args, now, stdin=None):
        return run('schedule.py', *args, *v, '--now', now, stdin=stdin)

    import os as _os
    old = _dt.timestamp(_dt(2026, 12, 1))
    for n in ('Morning prep.md', 'Weekly lint.md'):
        _os.utime(routines / n, (old, old))  # written on 2026-12-01
    code, out, _ = sched('due', now='2026-12-21T08:00')  # a Monday
    ids = [d['id'] for d in out['due']]
    check('due: at-job in its window and a never-run every-job a week after it was written', set(ids) == {'job:Weekly lint', 'job:Morning prep'}, out)
    code, out, _ = sched('list', now='2026-12-21T08:00')
    check('list works with jobs present', code == 0 and any(j['id'] == 'job:Weekly lint' and j['added'].startswith('2026-12-01') for j in out['jobs']), out)
    (routines / 'Fresh every.md').write_text('---\ntype: routine\noperation: review\nevery: 4w\n---\n', encoding='utf-8')
    code, out, _ = run('schedule.py', 'due', *v)
    check('a new every-job is not due until a full interval after it was written', 'job:Fresh every' not in [d['id'] for d in out['due']], out)
    (routines / 'Fresh every.md').unlink()
    check('due: invalid page reported, not run', any('Broken.md' in p for p in out['problems']) and 'job:Broken' not in ids, out)
    check('due: watchlist past cadence only', [w['playlist'] for w in out['watchlists-due']] == ['Talks'], out)
    code, out, _ = sched('done', 'job:Morning prep', '--result', 'plan written', now='2026-12-21T08:01')
    page = (routines / 'Morning prep.md').read_text(encoding='utf-8')
    check('done writes last-run into the page', code == 0 and 'last-run: "2026-12-21T08:01' in page and 'last-result: "plan written"' in page, page)
    code, out, _ = sched('done', 'job:Morning prep', now='2026-12-21T08:05')
    check('done refuses a job that already ran', code == 1, out)
    code, out, _ = sched('due', now='2026-12-21T20:00')
    check('not due again until the next slot', 'job:Morning prep' not in [d['id'] for d in out['due']], out)
    code, out, _ = sched('due', now='2026-12-22T20:00')
    check('a slot past its window is missed, not run', 'job:Morning prep' not in [d['id'] for d in out['due']]
          and [m['id'] for m in out['missed']] == ['job:Morning prep'], out)
    code, out, _ = sched('due', now='2026-12-26T08:00')  # Saturday
    check('days filter', 'job:Morning prep' not in [d['id'] for d in out['due']], out)
    cfgf = vault / '_2b' / 'config' / 'schedule.json'
    cfgf.parent.mkdir(parents=True, exist_ok=True)
    cfgf.write_text(json.dumps({'config-version': 1, 'timezone': 'America/New_York'}), encoding='utf-8')
    code, out, _ = sched('due', now='2026-12-22T04:45-08:00')  # Tuesday 07:45 in New York
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo('America/New_York')
        check('job times are in the schedule timezone', 'job:Morning prep' in [d['id'] for d in out['due']], out)
    except Exception:
        pass
    cfgf.write_text(json.dumps({'config-version': 1, 'holidays': ['2026-12-24', 'not-a-date']}), encoding='utf-8')
    code, out, _ = sched('due', now='2026-12-24T07:45')  # Thursday, a holiday
    check('jobs skip holidays', 'job:Morning prep' not in [d['id'] for d in out['due']]
          and 'job:Weekly lint' not in [d['id'] for d in out['due']]
          and all(not m['slot'].startswith('2026-12-24') for m in out.get('missed') or []), out)
    page = routines / 'Morning prep.md'
    keep = page.read_text(encoding='utf-8')
    page.write_text(keep.replace('status: active', 'status: active\non-holidays: run'), encoding='utf-8')
    _os.utime(page, (old, old))
    code, out, _ = sched('due', now='2026-12-24T07:45')
    check('on-holidays: run still runs', 'job:Morning prep' in [d['id'] for d in out['due']], out)
    page.write_text(keep, encoding='utf-8')
    _os.utime(page, (old, old))
    code, out, _ = sched('check', now='2026-12-24T07:45')
    check('check names a bad holiday', any('not-a-date' in p for p in out['problems']), out)
    cfgf.unlink()
    earlier = (_dt.now() - _td(hours=1)).strftime('%H:%M')
    (routines / 'Fresh.md').write_text(f'---\ntype: routine\noperation: lint\nat: ["{earlier}"]\n---\n', encoding='utf-8')
    code, out, _ = run('schedule.py', 'due', *v)
    check('a job just written has no missed or due slot before it', 'job:Fresh' not in [d['id'] for d in out['due']]
          and 'job:Fresh' not in [m['id'] for m in out.get('missed') or []], out)
    (routines / 'Fresh.md').unlink()

    code, out, _ = sched('add-trigger', now='2026-12-21T08:10', stdin=json.dumps({
        'operation': 'prep-meeting standup', 'recheck': True, 'created-by': 'plan-day',
        'when': {'event': {'source': 'work-calendar', 'id': 'ev1', 'start': '2026-12-21T10:00'}, 'offset': '-15m'}}))
    tid = out.get('id', '')
    check('add event trigger', code == 0 and out['due'].startswith('2026-12-21T09:45') and out['expires'].startswith('2026-12-21T10:00'), out)
    check('adding with no clock shows the reminder', 'tick --vault' in (out.get('reminder') or ''), out)
    code, out, _ = sched('add-trigger', now='2026-12-21T08:12', stdin=json.dumps({
        'operation': 'prep-meeting standup', 'recheck': True, 'created-by': 'plan-day',
        'when': {'event': {'source': 'work-calendar', 'id': 'ev1', 'start': '2026-12-21T10:00'}, 'offset': '-15m'}}))
    check('adding an identical waiting trigger returns the existing one', code == 0 and out.get('id') == tid and out.get('existing') is True
          and sum(1 for t in json.loads((routines / 'Triggers.json').read_text(encoding='utf-8'))['triggers'] if t.get('status') == 'pending') == 1, out)
    code, out, _ = sched('add-trigger', now='2026-12-21T08:10', stdin='{"operation": "x", "when": {}}')
    check('add refuses a trigger without a time', code == 1, out)
    code, out, _ = sched('due', now='2026-12-21T09:00')
    check('trigger upcoming', tid not in [d['id'] for d in out['due']] and tid in [u['id'] for u in out['upcoming']], out)
    code, out, _ = sched('update-trigger', tid, now='2026-12-21T09:00', stdin=json.dumps(
        {'when': {'event': {'source': 'work-calendar', 'id': 'ev1', 'start': '2026-12-21T11:00'}, 'offset': '-15m'}}))
    check('recheck moves a trigger', code == 0 and out['due'].startswith('2026-12-21T10:45'), out)
    code, out, _ = sched('due', now='2026-12-21T10:50')
    due = {d['id']: d for d in out['due']}
    check('trigger due with recheck', tid in due and due[tid]['recheck'], out)
    code, out, _ = sched('due', now='2026-12-21T11:05')
    check('trigger past its expiry is not run', tid not in [d['id'] for d in out['due']] and [e['id'] for e in out['expired']] == [tid], out)
    code, out, _ = sched('prune', now='2026-12-21T11:05')
    check('prune marks expired', out['expired'] == [tid], out)
    code, out, _ = sched('done', tid, now='2026-12-21T11:06')
    check('done refuses a finished trigger', code == 1, out)
    code, out, _ = sched('add-trigger', now='2026-12-21T12:00', stdin=json.dumps({'operation': 'query follow up', 'when': {'at': '2027-01-04T09:00'}}))
    t2 = out.get('id', '')
    code, out, _ = sched('done', t2, '--status', 'held', '--result', 'source missing', now='2027-01-04T09:05')
    check('trigger held', code == 0 and out['status'] == 'held', out)
    md = (routines / 'Triggers.md').read_text(encoding='utf-8')
    check('Triggers.md rendered', '## Waiting' in md and 'source missing' in md and 'expired' in md, md)
    code, out, _ = sched('prune', now='2027-03-01T00:00')
    check('prune removes old finished triggers', sorted(out['removed']) == sorted([tid, t2]), out)

    code, out, _ = sched('lock', 'take', '--owner', 'a', now='2026-12-21T12:00')
    code2, out2, _ = sched('lock', 'take', '--owner', 'b', now='2026-12-21T12:10')
    check('lock taken once', code == 0 and code2 == 1 and out2['held-by']['owner'] == 'a', [out, out2])
    code, out, _ = sched('lock', 'take', '--owner', 'b', now='2026-12-21T14:00')
    check('stale lock is cleared', code == 0, out)
    code, out, _ = sched('lock', 'release', '--owner', 'a', now='2026-12-21T14:00')
    check('release refuses another owner', code == 1, out)
    sched('lock', 'release', '--owner', 'b', now='2026-12-21T14:00')

    code, out, _ = sched('check', now='2026-12-21T08:00')
    check('check: no clock set', code == 1 and any('no clock' in p for p in out['problems']) and out['reminder'], out)
    code, out, _ = sched('reminder', now='2026-12-21T08:00')
    check('reminder', code == 0 and 'tick --vault' in out['command'] and out['example']['command'], out)

    (routines / 'Broken.md').unlink()
    agent = vault.parent / 'agent.py'
    agent.write_text('import sys, pathlib\npathlib.Path("ran.txt").write_text(" ".join(sys.argv[1:]))\n', encoding='utf-8')
    cmd = subprocess.list2cmdline([sys.executable, str(agent)])
    for path, val in [('clock', 'scheduler'), ('interval', '10'), ('agent-command', json.dumps(cmd + ' {prompt}'))]:
        code, out, _ = run('config.py', 'set', 'schedule', path, val, *v)
        check(f'schedule set {path}', code == 0, out)
    code, out, _ = sched('done', 'job:Weekly lint', now='2026-12-21T08:00')
    (vault / 'Routines' / 'Watchlists.md').unlink()
    code, out, _ = sched('tick', now='2026-12-21T07:00')
    check('tick with nothing due starts nothing', code == 0 and not out['ran'] and out['reason'] == 'nothing due'
          and not (vault / 'ran.txt').exists(), out)
    me = out['machine']
    code, out, _ = sched('tick', now='2026-12-22T07:40')
    check('tick runs the agent when something is due', code == 0 and out['ran'] and out['exit'] == 0
          and 'run-due' in (vault / 'ran.txt').read_text(encoding='utf-8'), out)
    check('tick leaves no lock', not (vault / '_2b' / 'run-due.lock').exists())
    (vault / 'ran.txt').unlink()
    run('config.py', 'set', 'schedule', 'machines', json.dumps(['other-box', me]), *v)
    state = json.loads((vault / '_2b' / 'schedule-state.json').read_text(encoding='utf-8'))
    state['machines']['other-box'] = {'last-tick': '2026-12-22T07:35'}
    (vault / '_2b' / 'schedule-state.json').write_text(json.dumps(state), encoding='utf-8')
    code, out, _ = sched('tick', now='2026-12-22T07:41')
    check('a lower machine stands by', not out['ran'] and 'standing by' in out['reason'] and not (vault / 'ran.txt').exists(), out)
    code, out, _ = sched('check', now='2026-12-22T07:42')
    check('check: clock seen', not any('tick' in p for p in out['problems']), out)

    for f in failures:
        print('FAIL', f)
    print(f'core/scripts self-test: {len(failures)} failure(s)')
    sys.exit(1 if failures else 0)


def store_tests(vault, tmp):
    import os
    sys.path.insert(0, str(HERE))
    import store
    target = vault / 'Work' / 'Notes' / 'page.md'
    (vault / 'Work' / 'Notes').mkdir(parents=True)
    for d in (vault / 'Work', vault / 'Work' / 'Notes', vault):
        (d / '.gitkeep').write_text('', encoding='utf-8')
    real, calls = os.replace, []

    def busy(a, b):
        calls.append(b)
        if len(calls) < 3:
            raise PermissionError(13, 'in use', str(b))
        real(a, b)
    os.replace, store.REPLACE_PAUSE = busy, 0.01
    try:
        store.write_text(target, 'hello\n')
    finally:
        os.replace = real
    import builtins
    real_open, opens = builtins.open, []

    def held(f, *a, **k):
        if str(f) == str(target):
            opens.append(f)
            if len(opens) < 3:
                raise PermissionError(13, 'in use', str(f))
        return real_open(f, *a, **k)
    builtins.open = held
    try:
        text = store.read_text(target)
    finally:
        builtins.open = real_open
    check('a read retries while the file is busy', text == 'hello\n' and len(opens) == 3, opens)
    target.write_bytes(b'\xef\xbb\xbfwith a mark\r\n')
    check('a read drops a byte-order mark', store.read_text(target) == 'with a mark\r\n' and store.read_text(target, None) == 'with a mark\n')
    check('a save retries while the file is busy', target.read_text(encoding='utf-8') == 'hello\n' and len(calls) == 3, calls)
    check('a write removes the placeholders above it, up to the vault root',
          not (vault / 'Work' / '.gitkeep').exists() and not (vault / 'Work' / 'Notes' / '.gitkeep').exists()
          and (vault / '.gitkeep').exists(), list(vault.rglob('.gitkeep')))
    outside = tmp / 'elsewhere'
    outside.mkdir()
    (outside / '.gitkeep').write_text('', encoding='utf-8')
    store.write_text(outside / 'x.md', 'x\n')
    check('a write outside a vault removes no placeholder', (outside / '.gitkeep').exists())
    (vault / '.gitkeep').unlink()


def adapter_tests(vault, fw, v):
    (fw / 'core' / 'ops').mkdir(parents=True, exist_ok=True)
    (fw / 'core' / 'ops' / 'demo-core.md').write_text(
        '---\nname: demo-core\nkind: core-op\ncommands:\n  - {"name": "tidy", "args": "", "description": "Tidy the vault"}\n---\n\n# Operation: tidy\n', encoding='utf-8')
    (fw / 'modules' / 'demo' / 'module.md').write_text(
        '---\nname: demo\noperations: [log-thing]\ncommands:\n  - {"name": "log-thing", "args": "<thing>", "description": "Log a thing"}\n---\n\nOperation: log-thing\n', encoding='utf-8')
    (fw / 'manifest.json').write_text('{"release": "9.9"}', encoding='utf-8')
    lock = vault / '_2b' / 'lock.json'
    lock.write_text(json.dumps({'enabled': ['demo'], 'standard-files': {}}), encoding='utf-8')
    (vault / 'CLAUDE.md').write_text('stub\n', encoding='utf-8')
    (vault / 'AGENTS.md').write_text('stub\n', encoding='utf-8')
    instr = vault / '2b-instructions.md'

    def setting(value):
        instr.write_text('# test\n\n## Vault config\n\n' + (f'- command-adapters: {value}\n' if value else '') + '\n## Style\n', encoding='utf-8')

    setting(None)
    code, out, _ = run('adapters.py', 'plan', *v)
    check('adapters: nothing without the setting', code == 0 and out['add'] == [] and 'note' in out, out)
    setting('on')
    code, out, _ = run('adapters.py', 'plan', *v)
    want = {'.claude/skills/2b-tidy/SKILL.md', '.claude/skills/2b-log-thing/SKILL.md', '.agents/skills/2b-tidy/SKILL.md',
            '.agents/skills/2b-tidy/agents/openai.yaml', '.agents/skills/2b-log-thing/SKILL.md', '.agents/skills/2b-log-thing/agents/openai.yaml'}
    check('adapters: plan for both agents', set(out['add']) == want, out)
    code, out, _ = run('adapters.py', 'write', *v)
    sk = (vault / '.claude/skills/2b-log-thing/SKILL.md').read_text(encoding='utf-8')
    check('adapters: written', code == 0 and set(out['written']) == want, out)
    check('adapters: claude skill content', 'disable-model-invocation: true' in sk and 'argument-hint: "<thing>"' in sk
          and 'Operation: log-thing $ARGUMENTS' in sk and '2b-generated: adapter release=9.9' in sk, sk)
    yml = (vault / '.agents/skills/2b-tidy/agents/openai.yaml').read_text(encoding='utf-8')
    check('adapters: codex implicit invocation off', 'allow_implicit_invocation: false' in yml and yml.startswith('# 2b-generated'), yml)
    code, out, _ = run('adapters.py', 'check', *v)
    check('adapters: check clean', code == 0 and out['ok'] and out['unchanged'] == 6, out)
    rec = json.loads(lock.read_text(encoding='utf-8'))['standard-files'].get('command-adapters', {})
    check('adapters: recorded in lock', rec.get('decision') == 'generated' and rec.get('files') == 6, rec)

    edited = vault / '.claude/skills/2b-tidy/SKILL.md'
    edited.write_text(edited.read_text(encoding='utf-8') + 'my note\n', encoding='utf-8')
    (vault / '.claude/skills/2b-log-thing/SKILL.md').write_text('---\nname: mine\n---\nhand made\n', encoding='utf-8')
    code, out, _ = run('adapters.py', 'check', *v)
    check('adapters: edited and unmarked files flagged', code == 1 and out['drift']['edited'] == ['.claude/skills/2b-tidy/SKILL.md']
          and out['drift']['conflict'] == ['.claude/skills/2b-log-thing/SKILL.md'], out)
    code, out, _ = run('adapters.py', 'write', *v)
    check('adapters: edited kept without yes, unmarked never touched', 'my note' in edited.read_text(encoding='utf-8')
          and 'hand made' in (vault / '.claude/skills/2b-log-thing/SKILL.md').read_text(encoding='utf-8'), out)
    code, out, _ = run('adapters.py', 'write', '--include-edited', *v)
    check('adapters: edited replaced on yes', 'my note' not in edited.read_text(encoding='utf-8')
          and 'hand made' in (vault / '.claude/skills/2b-log-thing/SKILL.md').read_text(encoding='utf-8'), out)
    (vault / '.claude/skills/2b-log-thing/SKILL.md').unlink()

    (fw / 'manifest.json').write_text('{"release": "9.10"}', encoding='utf-8')
    code, out, _ = run('adapters.py', 'check', *v)
    check('adapters: new release is out of date', code == 1 and len(out['drift']['out-of-date']) == 5 and len(out['drift']['missing']) == 1, out)
    run('adapters.py', 'write', *v)
    lock.write_text(json.dumps({'enabled': [], 'standard-files': {}}), encoding='utf-8')
    code, out, _ = run('adapters.py', 'write', *v)
    check('adapters: disabled module removed', sorted(out['removed']) == sorted(p for p in want if 'log-thing' in p)
          and not (vault / '.agents/skills/2b-log-thing').exists(), out)
    setting('off')
    code, out, _ = run('adapters.py', 'write', *v)
    check('adapters: off removes all', len(out['removed']) == 3 and not list((vault / '.claude' / 'skills').glob('2b-*')), out)


if __name__ == '__main__':
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print(__doc__)
        sys.exit(0)
    main()
