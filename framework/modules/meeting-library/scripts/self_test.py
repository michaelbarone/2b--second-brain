"""Self-test for modules/meeting-library/scripts: builds a temporary vault and runs library.py as an agent would.

Usage: python -E -P modules/meeting-library/scripts/self_test.py      (exit code 0 when every check passes)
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
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(HERE / 'library.py'), *args],
                       capture_output=True, text=True, encoding='utf-8')
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        out = r.stdout
    return r.returncode, out, r.stderr


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8', newline='\n')
    return p


def jfile(tmp, name, obj):
    return str(write(Path(tmp) / name, json.dumps(obj)))


def setup(vault, base_enabled=True):
    write(vault / '2b-instructions.md', '# test\n')
    write(vault / '_2b' / 'lock.json', json.dumps({'enabled': ['personal-crm-relationships', 'professional-base', 'meeting-library']
                                                   if base_enabled else ['meeting-library']}))
    write(vault / '_2b' / 'config' / 'meeting-library.json', json.dumps({
        'series': [
            {'key': 'retro', 'name': 'Sprint Retro', 'type': 'ceremony', 'visibility': 'contained:team',
             'match': {'recurring-id': 'rec-retro'}},
            {'key': '1on1-sam', 'name': '1:1 with Sam', 'type': '1on1-user-leads', 'visibility': 'shared:sam-pair',
             'match': {'title': 'Sam / Me', 'attendees': ['sam@example.com']}},
            {'key': 'planning', 'name': 'Planning', 'type': 'project', 'match': {'title': 'planning'}, 'not-before': D(5)},
        ],
        'ignored': [{'title': 'lunch'}],
        'user-ids': ['me@example.com'],
    }))
    write(vault / '_2b' / 'config' / 'sources.json', json.dumps({'contexts': [
        {'id': 'team', 'kind': 'group', 'name': 'Team', 'members': ['Sam Lee', 'Bo Park', 'Cy Ng']},
        {'id': 'sam-pair', 'kind': 'pair', 'name': 'Sam and me'},
        {'id': 'atlas', 'kind': 'project', 'name': 'Atlas'},
    ]}))
    c = vault / 'Contacts'
    write(c / 'Me.md', '---\ntype: contact\nself: true\nids: [email:me@example.com]\nmanager: "[[Ana Diaz]]"\n'
                       'reports: ["[[Sam Lee]]", "[[Bo Park]]"]\n---\n# Me\n')
    write(c / 'Sam Lee.md', '---\ntype: contact\nids: [email:sam@example.com]\nmanager: "[[Me]]"\n---\n# Sam\n')
    write(c / 'Bo Park.md', '---\ntype: contact\nids: [email:bo@example.com]\nmanager: "[[Me]]"\n---\n# Bo\n')
    write(c / 'Cy Ng.md', '---\ntype: contact\nids: [email:cy@example.com]\n---\n# Cy\n')
    write(c / 'Ana Diaz.md', '---\ntype: contact\nids: [email:ana@example.com]\nmanager: "[[Vi Chu]]"\n---\n# Ana\n')
    write(c / 'Vi Chu.md', '---\ntype: contact\nids: [email:vi@example.com]\n---\n# Vi\n')


def match_tests(vault, tmp, v):
    items = [
        {'title': 'Retro', 'start': D(1), 'recurring-id': 'rec-retro', 'event-id': 'e1'},
        {'title': 'Sam / Me weekly', 'start': D(2), 'attendees': ['me@example.com', 'SAM@example.com'], 'event-id': 'e2'},
        {'title': 'Q1 planning', 'start': D(1), 'attendees': ['me@example.com', 'x@example.com']},
        {'title': 'Q1 planning', 'start': D(9), 'attendees': []},
        {'title': 'Chat', 'start': D(1), 'attendees': ['me@example.com', 'bo@example.com']},
        {'title': 'Catch up', 'start': D(1), 'attendees': ['me@example.com', 'vi@example.com']},
        {'title': 'Sync', 'start': D(1), 'attendees': ['me@example.com', 'sam@example.com', 'bo@example.com', 'cy@example.com']},
        {'title': 'Atlas review', 'start': D(1), 'attendees': ['me@example.com', 'x@example.com', 'y@example.com']},
        {'title': 'Team lunch', 'start': D(1)},
        {'title': 'Random', 'start': D(1), 'attendees': ['me@example.com', 'x@example.com', 'y@example.com']},
    ]
    code, out, err = run('match', '--items', jfile(tmp, 'items.json', items), *v)
    r = out['items'] if code == 0 else []
    check('match runs', code == 0 and len(r) == 10, (code, out, err))
    if len(r) != 10:
        return
    check('recurring id is high', r[0]['series'] == 'retro' and r[0]['confidence'] == 'high', r[0])
    check('title and attendees is high', r[1]['series'] == '1on1-sam' and r[1]['confidence'] == 'high', r[1])
    check('title alone is low', r[2]['series'] == 'planning' and r[2]['confidence'] == 'low', r[2])
    check('not-before skips older', r[3]['series'] is None, r[3])
    check('fallback: report 1:1', r[4]['guess'] == {'type': '1on1-user-leads', 'with': 'Bo Park'}, r[4])
    check('fallback: skip-level 1:1', r[5]['guess'] == {'type': '1on1-other-leads', 'with': 'Vi Chu'}, r[5])
    check('fallback: standing group', r[6]['guess'] == {'type': 'standing-group', 'context': 'team'}, r[6])
    check('fallback: project', r[7]['guess'] == {'type': 'project', 'context': 'atlas'}, r[7])
    check('ignored', r[8].get('ignored') is True, r[8])
    check('unclear', r[9]['guess'] == {'type': 'unclear'}, r[9])
    check('counts', out['unclear'] == 6 and out['low-confidence'] == 1, out)
    cfgp = vault / '_2b' / 'config' / 'meeting-library.json'
    keep = cfgp.read_text(encoding='utf-8')
    cfg = json.loads(keep)
    cfg['series'] = [{'key': 'pair', 'name': 'Pair', 'type': 'other', 'match': {'attendees': ['sam@example.com']}},
                     {'key': 'pair2', 'name': 'Pair 2', 'type': 'other', 'match': {'recurring-id': 'rec-pair', 'attendees': ['sam@example.com']}}] \
        + cfg['series'] + [{'key': 'standup', 'name': 'Standup', 'type': 'ceremony', 'match': {'recurring-id': 'rec-standup'}}]
    cfgp.write_text(json.dumps(cfg), encoding='utf-8')
    code, out, _ = run('match', '--items', jfile(tmp, 'order.json', [
        {'title': 'Standup', 'start': D(1), 'recurring-id': 'rec-standup', 'attendees': ['sam@example.com']},
        {'title': 'Chat', 'start': D(1), 'recurring-id': 'rec-new', 'attendees': ['sam@example.com']}]), *v)
    r = out['items'] if code == 0 else [{}, {}]
    check('the recurring event wins over an earlier attendee match', r[0].get('series') == 'standup' and r[0]['confidence'] == 'high', out)
    check('a series tied to another recurring event never matches', r[1].get('series') == 'pair', out)
    cfgp.write_text(keep, encoding='utf-8')
    items = [{'title': "New Year's Day", 'start': D(2), 'kind': 'holiday'},
             {'title': 'Retro', 'start': D(2) + 'T10:00', 'recurring-id': 'rec-retro'},
             {'title': 'Dentist', 'start': D(1) + 'T15:00', 'event-id': 'den1'}]
    code, out, _ = run('match', '--items', jfile(tmp, 'off.json', items), *v)
    r = out['items']
    check('a holiday is no meeting, and a meeting that day is marked', r[0].get('day-off-event') and not r[0]['series']
          and r[1].get('day-off') and r[1]['series'] == 'retro' and out['unclear'] == 1, out)
    code, out, _ = run('offered', '--event-id', 'den1', '--title', 'Dentist', '--answer', 'skip', '--date', D(1), *v)
    code, out, _ = run('match', '--items', jfile(tmp, 'off.json', items), *v)
    check('an offer answered is not asked again', out['items'][2]['ask'] is False and out['items'][2]['offered']['answer'] == 'skip'
          and out['unclear'] == 0, out)
    check('match keeps the event details', out['items'][1].get('recurring-id') == 'rec-retro', out)
    run('offered', '--event-id', 'den1', '--answer', 'later', '--date', D(3), *v)
    code, out, _ = run('match', '--items', jfile(tmp, 'off.json', items), *v)
    check('later: not asked again within a week of the answer', out['items'][2]['ask'] is False, out)
    code, out, _ = run('match', '--items', jfile(tmp, 'off.json', items), '--now', D(-5), *v)
    check('later: asked again once a week has passed since the answer, whatever the event date', out['items'][2]['ask'] is True, out)
    run('offered', '--event-id', 'den1', '--answer', 'skip', '--date', D(1), *v)
    code, out, _ = run('match', '--items', jfile(tmp, 'title.json', [{'title': 'Vendor demo', 'start': D(1), 'event-id': 'vd1'}]), *v)
    run('offered', '--title', 'Vendor demo', '--answer', 'skip', '--date', D(1), *v)
    code, out2, _ = run('match', '--items', jfile(tmp, 'title.json', [{'title': 'Vendor demo', 'start': D(1), 'event-id': 'vd1'}]), *v)
    check('an answer given by title matches the calendar event', out['items'][0]['ask'] is True and out2['items'][0]['ask'] is False, (out, out2))


def store_tests(vault, tmp, v):
    code, out, _ = run('window', *v)
    check('first window', code == 0 and out['first'] is True and out['from'] == D(28), out)

    t1 = write(Path(tmp) / 'retro.txt', 'Speaker 1: we ship Friday.\n')
    n1 = write(Path(tmp) / 'retro-notes.md', '# Notes\nShip Friday.\n')
    meta = {'series': 'retro', 'title': 'Retro', 'start': D(1) + 'T10:00', 'event-id': 'e1',
            'attendees': ['me@example.com', 'sam@example.com', 'Stranger'],
            'files': [{'path': str(t1), 'kind': 'transcript', 'source': 'krisp', 'item-id': 'k1', 'modified': D(1)},
                      {'path': str(n1), 'kind': 'notes', 'source': 'docs', 'item-id': 'g1', 'modified': D(1)}]}
    code, out, err = run('add', '--meta', jfile(tmp, 'm1.json', meta), *v)
    check('add creates', code == 0 and out['created'] and out['status'] == 'needs-summary' and len(out['added']) == 2, (out, err))
    rel = out.get('meeting', '') if isinstance(out, dict) else ''
    mdir = vault / 'Work' / 'Meetings' / rel
    rec = json.loads((mdir / 'meeting.json').read_text(encoding='utf-8')) if (mdir / 'meeting.json').exists() else {}
    check('add stores visibility and attendees', rec.get('visibility') == 'contained:team'
          and {'value': 'sam@example.com', 'page': 'Sam Lee'} in rec.get('attendees', [])
          and {'value': 'Stranger'} in rec.get('attendees', []), rec)
    check('folder name', rel == f'retro/{D(1)} Retro', rel)
    sys.path.insert(0, str(HERE))
    import library
    check('safe names read well', library.safe_name('Sam / Alex 1:1') == 'Sam - Alex 1-1'
          and library.safe_name('Plan: km/h') == 'Plan - km per h', library.safe_name('Sam / Alex 1:1'))
    code, out, _ = run('index', '--now', '2030-01-02', *v)
    mi = (vault / 'Work' / 'Meetings' / 'Meeting Index.md').read_text(encoding='utf-8')
    check('--now is the date the index is updated on', code == 0 and 'updated: 2030-01-02' in mi, mi[:300])

    code, out, _ = run('add', '--meta', jfile(tmp, 'm1.json', meta), *v)
    check('add again is unchanged', code == 0 and not out['created'] and out['added'] == [] and len(out['unchanged']) == 2, out)
    code, out, _ = run('add', '--meta', jfile(tmp, 'm1b.json', dict(meta, end=D(1) + 'T10:30', **{'recurring-id': 'rec-retro'})), *v)
    filled = json.loads((mdir / 'meeting.json').read_text(encoding='utf-8')) if (mdir / 'meeting.json').exists() else {}
    check('add fills a stored meeting\'s empty fields', code == 0 and sorted(out.get('filled') or []) == ['end', 'recurring-id']
          and filled.get('recurring-id') == 'rec-retro', out)

    code, out, _ = run('match', '--items', jfile(tmp, 'i2.json', [{'title': 'Retro', 'start': D(1), 'event-id': 'e1'}]), *v)
    check('match marks stored', out['items'][0].get('stored') == rel, out)

    bad = {'overview': 'Shipping plan.', 'key-points': [{'text': 'He said "we will absolutely ship this on Friday no matter what happens"', 'people': ['Sam Lee']}],
           'tasks': [{'text': 'Ship'}], 'sources-read': ['nope.txt']}
    code, out, _ = run('summary', rel, '--file', jfile(tmp, 's-bad.json', bad), *v)
    probs = ' '.join(out.get('problems', [])) if isinstance(out, dict) else ''
    check('summary refuses', code == 1 and 'quote over' in probs and 'owner' in probs and 'nope.txt' in probs, out)

    good = {'overview': 'Release timing.', 'key-points': [{'text': 'Release is on track', 'people': ['Sam Lee']}],
            'decisions': [{'text': 'Ship Friday', 'people': ['Sam Lee', 'Bo Park']}],
            'tasks': [{'owner': 'Sam Lee', 'text': 'Tag the release', 'due': D(-3)}, {'owner': 'unclear', 'text': 'Tell support'}],
            'open-questions': [], 'sources-read': [f['file'] for f in rec.get('files', [])]}
    code, out, _ = run('summary', rel, '--file', jfile(tmp, 's.json', good), *v)
    check('summary writes', code == 0 and out['written'] and out['unclear-owners'] == 1 and out['citation'] == f'Sprint Retro {D(1)}', out)
    md = (mdir / 'summary.md').read_text(encoding='utf-8') if (mdir / 'summary.md').exists() else ''
    check('summary.md', 'visibility: contained:team' in md and '- Ship Friday (people: Sam Lee, Bo Park)' in md, md)

    code, out, _ = run('used', rel, '--by', 'Outputs/Brief.md', *v)
    check('used records', code == 0 and out['used-by'] == ['Outputs/Brief.md'], out)
    write(t1, 'Speaker 1: we ship Monday.\n')
    meta2 = dict(meta, files=[dict(meta['files'][0], modified=D(0))])
    code, out, _ = run('add', '--meta', jfile(tmp, 'm2.json', meta2), *v)
    check('changed copy is a new version', code == 0 and len(out['new-versions']) == 1 and out['status'] == 'needs-summary'
          and out['outputs-to-review'] == ['Outputs/Brief.md'], out)
    check('old version kept', (mdir / f'transcript {D(1)}.txt').exists() and (mdir / f'transcript {D(0)}.txt').exists(),
          sorted(p.name for p in mdir.iterdir()))
    run('summary', rel, '--file', jfile(tmp, 's.json', good), *v)

    one = {'series': '1on1-sam', 'title': 'Sam / Me weekly', 'start': D(2) + 'T09:00', 'event-id': 'e2',
           'attendees': ['me@example.com', 'sam@example.com'],
           'files': [{'path': str(write(Path(tmp) / 'one.txt', 'talk')), 'kind': 'transcript', 'source': 'krisp', 'item-id': 'k2'}]}
    code, out, _ = run('add', '--meta', jfile(tmp, 'm3.json', one), *v)
    rel1 = out['meeting']
    s1 = {'overview': 'Weekly.', 'key-points': [{'text': 'Bo seems overloaded', 'people': ['Bo Park']},
                                                 {'text': 'Sam wants a stretch project', 'people': ['Sam Lee']}],
          'sources-read': [f'transcript {TODAY.isoformat()}.txt']}
    code, out, _ = run('summary', rel1, '--file', jfile(tmp, 's1.json', s1), *v)
    check('1:1 summary', code == 0 and out['written'], out)

    code, out, _ = run('query', '--person', 'Bo Park', *v)
    rows = out['results'] if code == 0 else []
    other = [x for x in rows if x['meeting'] == rel1]
    check('query by person', code == 0 and any(x['kind'] == 'decision' for x in rows) and other
          and other[0]['from-1on1-of'] == 'Sam Lee', rows)
    code, out, _ = run('query', '--person', 'sam@example.com', '--meeting', rel1, *v)
    check('own 1:1 items all count', code == 0 and len(out['results']) == 2 and 'from-1on1-of' not in out['results'][0], out)
    code, out, _ = run('query', '--owner', 'Sam Lee', *v)
    check('query by owner', code == 0 and [x['text'] for x in out['results']] == ['Tag the release'], out)
    code, out, _ = run('query', '--audience', 'contained:team', *v)
    check('audience filter', code == 0 and out['held-back-meetings'] == 1
          and all(x['meeting'] == rel for x in out['results']), out)
    code, out, _ = run('query', '--text', 'stretch', '--since', D(3), '--until', D(2), *v)
    check('text and dates', code == 0 and len(out['results']) == 1, out)

    old = {'series': 'retro', 'title': 'Retro', 'start': D(20) + 'T10:00', 'event-id': 'e0'}
    code, out, _ = run('add', '--meta', jfile(tmp, 'm4.json', old), *v)
    check('add without files waits', code == 0 and out['status'] == 'needs-notes', out)
    code, out, _ = run('status', *v)
    check('status sees overdue', code == 0 and len(out['past-retry-window']) == 1, out)
    code, out, _ = run('finish', *v)
    check('finish marks no-recording', code == 0 and len(out['marked-no-recording']) == 1 and out['last-sync'] == TODAY.isoformat(), out)
    code, out, _ = run('window', *v)
    check('later window overlaps', out['first'] is False and out['from'] == D(3), out)

    code, out, _ = run('reject', rel1, '--reason', 'group call at the same time', *v)
    check('reject drops files', code == 0 and out['rejected'] and not list((vault / 'Work' / 'Meetings' / rel1).glob('transcript*')), out)
    code, out, _ = run('match', '--items', jfile(tmp, 'i3.json', [{'title': 'X', 'start': D(1), 'item-id': 'k2'}]), *v)
    check('rejected never matches', out['items'][0].get('rejected') is True, out)

    cfg_p = vault / '_2b' / 'config' / 'meeting-library.json'
    cfg = json.loads(cfg_p.read_text(encoding='utf-8'))
    cfg['series'][0]['visibility'] = 'org'
    cfg_p.write_text(json.dumps(cfg), encoding='utf-8')
    code, out, _ = run('relabel', '--series', 'retro', *v)
    md = (mdir / 'summary.md').read_text(encoding='utf-8')
    check('relabel', code == 0 and len(out['changed']) == 2 and 'visibility: org' in md, out)

    code, out, _ = run('used', rel, '--by', 'Raw/R - Retro.md', '--mark', 'ingested', *v)
    check('mark ingested', code == 0 and out['processed']['ingested']['by'] == 'Raw/R - Retro.md', out)

    code, out, _ = run('show', rel, '--files', *v)
    check('show', code == 0 and out['summary']['overview'] == 'Release timing.' and len(out['files']) == 3, out)
    (vault / 'Work' / 'Meetings' / 'index.json').unlink()
    code, out, _ = run('index', *v)
    check('index rebuild', code == 0 and out['meetings'] == 3, out)
    idx = (vault / 'Work' / 'Meetings' / 'Meeting Index.md').read_text(encoding='utf-8')
    check('Meeting Index.md', 'Sprint Retro' in idx and 'summary.md' in idx, idx)

    code, out, _ = run('add', '--meta', jfile(tmp, 'm5.json', {'series': 'nope', 'title': 'x', 'start': D(1)}), *v)
    check('unknown series refused', code == 1 and 'unknown series' in out['error'], out)
    code, out, _ = run('add', '--meta', jfile(tmp, 'm6.json', {'title': 'Handed', 'start': D(1)}), *v)
    check('handed-over', code == 0 and out['meeting'].startswith('handed-over/'), out)
    code, out, _ = run('show', '../../_2b', *v)
    check('no path escape', code == 1, out)


def other_tests(tmp):
    vault = Path(tmp) / 'v2'
    setup(vault, base_enabled=False)
    write(vault / 'Raw' / 'R - Kickoff (2026-01-05).md', '---\ntype: source\nsource-type: meeting-transcript\n'
                                                         'meeting-date: 2026-01-05\nplatform: krisp\n---\n# R\n')
    write(vault / 'Raw' / 'R - Article.md', '---\ntype: source\nsource-type: article\n---\n# A\n')
    v = ['--vault', str(vault)]
    code, out, _ = run('migrate', *v)
    check('migrate lists transcripts', code == 0 and [x['page'] for x in out['transcripts']] == ['Raw/R - Kickoff (2026-01-05).md']
          and out['transcripts'][0]['platform'] == 'krisp', out)
    items = [{'title': 'Chat', 'start': D(1), 'attendees': ['me@example.com', 'bo@example.com']}]
    code, out, _ = run('match', '--items', jfile(tmp, 'i4.json', items), *v)
    check('no base: no report guess', code == 0 and out['items'][0]['guess'] == {'type': 'unclear'}, out)
    meta = {'title': 'Chat', 'start': D(1), 'attendees': ['Bo Park', 'Unknown Person']}
    code, out, _ = run('add', '--meta', jfile(tmp, 'm7.json', meta), *v)
    rec = json.loads((vault / 'Work' / 'Meetings' / out['meeting'] / 'meeting.json').read_text(encoding='utf-8'))
    check('no base: names resolve by page', {'value': 'Bo Park', 'page': 'Bo Park'} in rec['attendees'], rec)
    write(vault / '_2b' / 'config' / 'meeting-library.json', json.dumps({'sync': {'retry-days': 'x'}}))
    code, out, _ = run('status', *v)
    check('settings errors reported', code == 1 and 'errors' in out['error'], out)
    code, out, _ = run('nope', *v)
    check('usage exit 2', code == 2, code)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'v'
        setup(vault)
        v = ['--vault', str(vault)]
        match_tests(vault, tmp, v)
        store_tests(vault, tmp, v)
        other_tests(tmp)
    if failures:
        print(f'{len(failures)} failure(s):')
        for f in failures:
            print('  ' + f)
        sys.exit(1)
    print('meeting-library self-test: all checks passed')


if __name__ == '__main__':
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print(__doc__)
        sys.exit(0)
    main()
