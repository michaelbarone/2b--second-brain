"""Self-test for modules/follow-up-tracker/scripts: builds a temporary vault and runs tracker.py as an agent would.

Usage: python -E -P modules/follow-up-tracker/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, subprocess, sys, tempfile
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
failures = []
TODAY = date.today()
D = lambda n: (TODAY - timedelta(days=n)).isoformat()  # noqa: E731


def check(name, cond, detail=''):
    if not cond:
        failures.append(f'{name}: {detail}')


def run(*args):
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(HERE / 'tracker.py'), *args],
                       capture_output=True, text=True, encoding='utf-8')
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        out = r.stdout
    return r.returncode, out, r.stderr


def write(p, text):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8', newline='\n')
    return p


def jfile(tmp, name, obj):
    return str(write(Path(tmp) / name, json.dumps(obj)))


def setup(vault):
    write(vault / '2b-instructions.md', '# test\n')
    write(vault / '_2b' / 'config' / 'follow-up-tracker.json', json.dumps({
        'priority-rules': [{'match': {'source': 'mgr-plan'}, 'level': 'top'}, {'match': {'person-role': 'manager'}, 'level': 'high'},
                           {'match': {'series-type': 'ceremony'}, 'level': 'normal'}],
        'watched': [{'source': 'ops-channel', 'priority': 'high'}],
        'reminders': {'source': 'self-dm'}, 'recommend': {'mentions': 3, 'runs': 2}}))
    write(vault / '_2b' / 'config' / 'professional-base.json', json.dumps({'organization': {'working-hours': 'mon-fri 09:00-17:00'}}))
    write(vault / '_2b' / 'config' / 'sources.json', json.dumps({'sources': [{'id': 'ops-channel', 'kind': 'chat-channel', 'name': 'Ops',
                                                                              'locator': 'C1'}], 'sets': {}}))
    c = vault / 'Contacts'
    write(c / 'Me.md', '---\nself: true\nmanager: "[[Ana Diaz]]"\nreports: ["[[Sam Lee]]"]\n---\n# Me\n')
    write(c / 'Ana Diaz.md', '---\nmanager: "[[Vi Chu]]"\n---\n# Ana\n')
    write(c / 'Vi Chu.md', '---\n---\n# Vi\n')
    write(c / 'Sam Lee.md', '---\nmanager: "[[Me]]"\n---\n# Sam\n')


def main_tests(vault, tmp, v):
    code, out, err = run('run', 'start', *v)
    check('first run window', code == 0 and out['run']['from'] == D(14) and out['run']['first'] is True, (out, err))
    code, out, _ = run('cursor', 'set', '--source', 'ops-channel', '--to', '1700000000.1', *v)
    check('cursor set in a run', code == 0, out)
    items = [
        {'type': 'todo', 'text': 'Send the Q1 plan to Ana', 'person': 'Ana Diaz', 'due': D(-1),
         'source': {'citation': '1:1 with Ana ' + D(3), 'date': D(3), 'visibility': 'private', 'series-type': '1on1-other-leads'}},
        {'type': 'raise', 'text': 'Ask Sam about on-call', 'person': 'Sam Lee',
         'source': {'citation': 'Sprint Retro ' + D(20), 'date': D(20), 'visibility': 'contained:team', 'series-type': 'ceremony'}},
        {'type': 'aware', 'text': 'Budget freeze next quarter',
         'source': {'citation': 'planning doc', 'id': 'mgr-plan', 'date': D(2), 'visibility': 'private'}},
        {'type': 'waiting', 'text': 'Vendor quote', 'person': 'Vi Chu',
         'source': {'citation': 'Ops channel', 'id': 'ops-channel', 'link': 'https://chat/x/1', 'date': D(1), 'visibility': 'org'}},
        {'type': 'todo', 'text': 'Review the doc', 'person': 'Nobody Here',
         'source': {'citation': 'DM', 'date': D(1), 'visibility': 'org'}},
    ]
    code, out, err = run('add', '--file', jfile(tmp, 'a.json', items), *v)
    check('add', code == 0 and out['added'] == ['F0001', 'F0002', 'F0003', 'F0004', 'F0005'] and out['warnings'], (out, err))
    code, out, _ = run('list', *v)
    rows = {r['id']: r for r in out['items']} if code == 0 else {}
    check('priority: rule, manager, watched, default', rows.get('F0003', {}).get('priority') == 'top'
          and rows.get('F0001', {}).get('priority') == 'high' and rows.get('F0004', {}).get('priority') == 'high'
          and rows.get('F0002', {}).get('priority') == 'normal', {k: (r['priority'], r['priority-from']) for k, r in rows.items()})
    check('list order top first', out['items'][0]['id'] == 'F0003', [r['id'] for r in out['items']])
    check('age from first aware', rows.get('F0002', {}).get('age-days') == 20, rows.get('F0002'))
    check('due soon', rows.get('F0001', {}).get('due-soon') is True and rows.get('F0004', {}).get('due-soon') is False, rows.get('F0001'))

    dup = [{'type': 'raise', 'text': 'Ask  Sam about on-call!', 'person': 'Sam Lee',
            'source': {'citation': '1:1 with Sam ' + D(30), 'date': D(30), 'visibility': 'shared:sam'}},
           {'type': 'aware', 'text': 'Different words', 'source': {'citation': 'Ops', 'link': 'https://chat/x/1', 'date': D(1)}}]
    code, out, _ = run('add', '--file', jfile(tmp, 'd.json', dup), *v)
    check('duplicates merge', code == 0 and out['added'] == [] and out['merged'] == ['F0002', 'F0004'], out)
    code, out, _ = run('list', '--person', 'Sam Lee', *v)
    it = out['items'][0] if code == 0 and out['items'] else {}
    check('merge moves first-aware and combines visibility', it.get('first-aware') == D(30) and it.get('visibility') == 'private'
          and len(it.get('sources', [])) == 2, it)
    code, out, _ = run('list', '--audience', 'org', *v)
    check('audience filter', code == 0 and {r['id'] for r in out['items']} == {'F0005'} and out['held-back'] == 4, out)

    code, out, _ = run('add', '--file', jfile(tmp, 'b.json', [{'type': 'raise', 'text': 'x', 'source': {'citation': 'c'}}]), *v)
    check('raise needs a person', code == 1, out)
    code, out, _ = run('add', '--file', jfile(tmp, 'b2.json', [{'type': 'todo', 'text': 'x'}]), *v)
    check('item needs a source', code == 1, out)

    code, out, _ = run('edit', 'F0005', '--set', 'priority=high', '--set', 'horizon=this-week', *v)
    check('edit', code == 0 and out['item']['priority'] == 'high' and out['item']['priority-from'] == 'user', out)
    code, out, _ = run('edit', 'F0005', '--set', 'status=done', *v)
    check('status not editable', code == 1, out)
    code, out, _ = run('looks-done', 'F0004', '--evidence', 'Quote arrived in Ops', '--link', 'https://chat/x/2', *v)
    check('looks done', code == 0 and out['item']['status'] == 'looks-done', out)
    code, out, _ = run('close', 'F0004', '--status', 'done', *v)
    check('close needs the user', code == 1, out)
    code, out, _ = run('close', 'F0004', '--status', 'done', '--by-user', *v)
    check('close by user', code == 0 and out['item']['status'] == 'done', out)
    rem = [{'type': 'raise', 'text': 'Remind Ana re offsite', 'person': 'Ana Diaz', 'source': {'citation': 'reminder', 'id': 'self-dm'}}]
    code, out, _ = run('add', '--file', jfile(tmp, 'r.json', rem), *v)
    rid = out['added'][0]
    code, out, _ = run('close', rid, '--status', 'done', '--by-user', *v)
    check('reminder close offers the tool', code == 0 and out['offer-close-in-source'] is True, out)

    code, out, _ = run('mentions', 'add', '--file', jfile(tmp, 'm.json', [{'channel': 'C9', 'count': 2}, {'channel': 'C1', 'count': 5}]), *v)
    check('mentions counted', code == 0 and out['counted'] == 2, out)
    code, out, _ = run('mentions', 'add', '--file', jfile(tmp, 'm2.json', [{'channel': 'C9', 'count': 1, 'text': 'nope'}]), *v)
    check('mentions refuse text', code == 1, out)
    code, out, _ = run('report', *v)
    check('report', code == 0 and out['new']['todo'] == ['F0001', 'F0005'] and 'F0003' in out['top-high']
          and out['past-due'] == [] and 'F0001' in out['due-soon'] and out['private-note'].startswith('Every change'), out)
    code, out, _ = run('run', 'finish', '--complete', *v)
    check('finish', code == 0 and out['run']['status'] == 'complete', out)
    code, out, _ = run('cursor', 'set', '--source', 'ops-channel', '--to', 'x', *v)
    check('cursor refused outside a run', code == 1, out)

    code, out, _ = run('run', 'start', *v)
    check('second run starts at the last start', code == 0 and out['run']['from'] == TODAY.isoformat() and not out['run']['first'], out)
    run('mentions', 'add', '--file', jfile(tmp, 'm3.json', [{'channel': 'C9', 'count': 1}]), *v)
    code, out, _ = run('mentions', 'recommend', *v)
    check('recommend unwatched channels', code == 0 and [r['channel'] for r in out['recommend']] == ['C9'], out)
    code, out, _ = run('run', 'finish', *v)
    code, out, _ = run('run', 'start', *v)
    check('partial run is redone over its window', code == 0 and out['run']['redo'] is True, out)
    run('run', 'finish', '--complete', *v)

    code, out, _ = run('threads', 'add', '--file', jfile(tmp, 't.json', {'title': 'Reorg', 'prefix': 'leads', 'visibility': 'contained:leads'}), *v)
    check('thread add', code == 0 and out['thread']['id'] == 'leads-1', out)
    code, out, _ = run('threads', 'add', '--file', jfile(tmp, 't2.json', {'title': 'Hiring', 'id': 'hiring-q1'}), *v)
    check('thread add keeps the ID given', code == 0 and out['thread']['id'] == 'hiring-q1', out)
    code, out, _ = run('threads', 'add', '--file', jfile(tmp, 't3.json', [{'title': 'A'}]), *v)
    check('thread add says it takes one thread, not a list', code == 1 and 'not a list' in out['error'], out)
    code, out, _ = run('list', '--now', '2030-01-01', *v)
    ages = [r.get('age-days') for r in out.get('items') or []] if code == 0 else []
    check('--now is the date items are aged from', ages and min(a for a in ages if a is not None) > 365, out)
    code, out, _ = run('edit', 'F0002', '--set', 'thread=leads-1', *v)
    check('tag item', code == 0, out)
    code, out, _ = run('edit', 'F0002', '--set', 'thread=nope', *v)
    check('unknown thread refused', code == 1, out)
    run('threads', 'note', '--id', 'leads-1', '--text', 'Announced', '--summary', 'Announced, dates pending', *v)
    code, out, _ = run('threads', 'status', '--id', 'leads-1', '--to', 'closed', *v)
    check('thread close needs the user', code == 1, out)
    code, out, _ = run('threads', 'list', *v)
    check('thread list', code == 0 and out['threads'][0]['open-items'] == 1 and out['threads'][0]['summary'].startswith('Announced'), out)
    code, out, _ = run('threads', 'show', '--id', 'leads-1', *v)
    check('thread show', code == 0 and [i['id'] for i in out['items']] == ['F0002'], out)

    for n in range(3):
        run('run', 'start', *v)
        run('add', '--file', jfile(tmp, f's{n}.json', [{'type': 'aware', 'text': f'Kubernetes upgrade step {n}', 'person': 'Sam Lee',
                                                        'source': {'citation': f'c{n}', 'date': D(1)}}]), *v)
        run('run', 'finish', '--complete', *v)
    code, out, _ = run('threads', 'suggest', *v)
    check('thread suggest', code == 0 and any(s['word'] in ('kubernetes', 'upgrade') and len(s['items']) == 3 for s in out['suggestions']), out)

    code, out, _ = run('promote', 'F0001', *v)
    check('promote fields', code == 0 and out['card']['title'] == 'Send the Q1 plan to Ana', out)
    code, out, _ = run('promote', 'F0001', '--card', 'Q1 Plan', *v)
    check('promote link', code == 0 and '[[Q1 Plan]]' in out['item']['links'], out)
    code, out, _ = run('promote', 'F0002', *v)
    check('only todos promote', code == 1, out)

    text = (vault / 'Work' / 'Tracker' / 'Tracker.md').read_text(encoding='utf-8')
    threads_md = (vault / 'Work' / 'Tracker' / 'Threads.md').read_text(encoding='utf-8')
    check('tracker pages have the kernel\'s frontmatter', text.startswith('---\ntype: tracker-view\ncreated: ') and 'aliases: []\nvisibility: private\n---' in text
          and threads_md.startswith('---\ntype: tracker-threads\ncreated: '), text[:300])
    check('view', '## Top' in text and 'F0003 Budget freeze next quarter' in text and 'F0004' not in text, text)
    th = (vault / 'Work' / 'Tracker' / 'Threads.md').read_text(encoding='utf-8')
    check('threads view', 'leads-1 Reorg' in th, th)
    code, out, _ = run('check', *v)
    check('check finds unknown person', code == 1 and any('Nobody Here' in p for p in out['problems']), out)
    code, out, _ = run('nope', *v)
    check('usage exit 2', code == 2, code)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'v'
        setup(vault)
        main_tests(vault, tmp, ['--vault', str(vault)])
    if failures:
        print(f'{len(failures)} failure(s):')
        for f in failures:
            print('  ' + f)
        sys.exit(1)
    print('follow-up-tracker self-test: all checks passed')


if __name__ == '__main__':
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print(__doc__)
        sys.exit(0)
    main()
