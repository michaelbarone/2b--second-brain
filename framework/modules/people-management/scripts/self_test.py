"""Self-test for modules/people-management/scripts: builds a temporary vault and runs people_mgmt.py as an agent would.

Usage: python -E -P modules/people-management/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

HERE = Path(__file__).resolve().parent
failures = []
TODAY = ['--today', '2026-12-22']


def check(name, cond, detail=''):
    if not cond:
        failures.append(f'{name}: {detail}')


def run(*args):
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(HERE / 'people_mgmt.py'), *args],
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
    write(vault / '_2b' / 'lock.json', json.dumps({'enabled': ['personal-crm-relationships', 'professional-base', 'meeting-library',
                                                               'meeting-cadence', 'people-management']}))
    write(vault / '_2b' / 'config' / 'meeting-library.json', json.dumps({'series': [
        {'key': '1on1-sam', 'name': '1:1 with Sam', 'type': '1on1-user-leads', 'visibility': 'shared:sam-pair',
         'match': {'recurring-id': 'rec-sam'}},
        {'key': 'boss', 'name': '1:1 with Ana', 'type': '1on1-other-leads', 'match': {'recurring-id': 'rec-ana'}}],
        'user-ids': ['me@example.com']}))
    write(vault / '_2b' / 'config' / 'meeting-cadence.json', json.dumps({'series': {
        '1on1-sam': {'cadence': 'weekly', 'people': [{'page': 'Sam Lee', 'role': 'report'}],
                     'record': {'platform': 'local', 'location': 'Work/Cadence/1on1-sam/Record.md'}},
        'boss': {'cadence': 'biweekly', 'people': [{'page': 'Ana Diaz', 'role': 'manager'}]}}}))
    write(vault / '_2b' / 'config' / 'people-management.json', json.dumps({'rubric': {
        'name': 'Team ladder', 'levels': ['L2', 'L3', 'L4'],
        'areas': [{'id': 'delivery', 'name': 'Delivery', 'expectations': {'L3': 'Ships scoped work', 'L4': 'Leads multi-team work'}},
                  {'id': 'craft', 'name': 'Craft', 'expectations': {'L3': 'Solid reviews'}}]}}))
    write(vault / 'Contacts' / 'Alex Rivera.md', '---\nself: true\nids: [email:me@example.com]\n---\n# Alex\n')
    write(vault / 'Contacts' / 'Sam Lee.md', '---\nids: [email:sam@example.com]\nmanager: "[[Alex Rivera]]"\ntimeline: true\n'
                                             'level: L3\nroles: [qa-engineer]\ntime-off: ["2026-12-17..2026-12-18"]\n---\n# Sam\n')
    write(vault / '_2b' / 'config' / 'professional-base.json', json.dumps({'config-version': 1, 'roles': [{'id': 'qa-engineer', 'name': 'QA engineer'}]}))
    write(vault / 'Work' / 'Roles' / 'QA engineer.md', '---\ntype: role\nrole: qa-engineer\n---\n\n# QA engineer\n\n## Core responsibilities\n\n'
          '### Per event\n\n- C2 Write a test plan for each release\n\n## Extra criteria for senior and lead holders\n\n### Senior\n\n'
          '- A1 Sets the test strategy for a product area\n\n## Change log\n\nNone yet.\n')
    write(vault / 'Contacts' / 'Bo Chan.md', '---\nids: [email:bo@example.com]\n---\n# Bo\n')
    write(vault / 'Contacts' / 'Ana Diaz.md', '---\nids: [email:ana@example.com]\n---\n# Ana\n')
    write(vault / 'Work' / 'Meetings' / 'index.json', json.dumps({'meetings': [
        {'meeting': '1on1-sam/2026-11-23 Sam', 'series': '1on1-sam', 'start': '2026-11-23T10:00', 'status': 'summarized'},
        {'meeting': '1on1-sam/2026-12-02 Sam', 'series': '1on1-sam', 'start': '2026-12-02T10:00', 'status': 'summarized'},
        {'meeting': '1on1-sam/2026-12-14 Sam', 'series': '1on1-sam', 'start': '2026-12-14T10:00', 'status': 'needs-summary'}],
        'rejected': []}))
    write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'runs.json', json.dumps({'runs': [
        {'kind': 'wrap', 'occurrence': '2026-11-23', 'at': '2026-11-23T11:00:00'}]}))
    write(vault / 'Work' / 'Briefings' / '2026-12-14' / '1on1-sam 2026-12-14.md', '---\ntype: briefing\n---\n')


def record(goal_progress, criteria, actions, week):
    return (f'## Week of {week}\n\n### Sam\'s topics\n\n- Growth plan\n\n### Alex\'s topics\n\n### Goals\n\n'
            'Goal G1: Lead the migration\nSet: 2026-11-23 \u00b7 Target: 2027-03-31 \u00b7 Status: On track\nSuccess criteria:\n'
            + ''.join(f'- {c}\n' for c in criteria) + 'Progress this week:\n' + ''.join(f'- {p}\n' for p in goal_progress)
            + '\n### Action items\n\n' + ''.join(f'- {a}\n' for a in actions) + '\n### Notes\n\n')


def tests(vault, tmp, v):
    code, out, err = run('people', *v)
    check('people', code == 0 and [(p['page'], p['series'], p['career-record']) for p in out['people']] ==
          [('Alex Rivera', 'boss', True), ('Sam Lee', '1on1-sam', False)], (out, err))
    cal = [{'start': '2026-12-09T10:00', 'end': '2026-12-09T10:30', 'event-id': 'e9', 'status': 'cancelled'},
           {'start': '2026-12-14T10:00', 'original-start': '2026-12-11T10:00', 'event-id': 'e14'},
           {'start': '2026-12-28T10:00', 'event-id': 'e28'}]
    code, out, err = run('timeline', 'build', '--person', 'Sam Lee', '--calendar', jfile(tmp, 'cal.json', cal), *TODAY, *v)
    tl = json.loads((vault / 'Work' / 'People' / 'Sam Lee' / 'timeline.json').read_text(encoding='utf-8')) if code == 0 else {}
    rows = [(e['period'], e['status']) for e in tl.get('entries') or []]
    check('timeline one entry per period, never sparser', code == 0 and rows == [
        ('2026-11-23', 'held'), ('2026-11-30', 'held'), ('2026-12-07', 'not held'), ('2026-12-14', 'held (moved)'),
        ('2026-12-21', 'no 1:1'), ('2026-12-28', 'upcoming')], (rows, out, err))
    e14 = next((e for e in tl.get('entries') or [] if e['period'] == '2026-12-14'), {})
    check('timeline entry details', e14.get('days-since-held') == 12 and e14.get('briefing') == 'Work/Briefings/2026-12-14/1on1-sam 2026-12-14.md'
          and tl['entries'][0]['wrapped'] is True and e14.get('citation') == '1on1-sam/2026-12-14 Sam', e14)
    runs_p = vault / 'Work' / 'Cadence' / '1on1-sam' / 'runs.json'
    keep_runs = runs_p.read_text(encoding='utf-8')
    runs_p.write_text(json.dumps({'runs': json.loads(keep_runs)['runs'] + [
        {'kind': 'wrap', 'occurrence': '2026-12-21', 'held': '2026-12-22', 'at': '2026-12-22T11:00:00'}]}), encoding='utf-8')
    code, out, err = run('timeline', 'build', '--person', 'Sam Lee', '--calendar', jfile(tmp, 'cal-w.json', cal + [
        {'start': '2026-12-22T10:00', 'event-id': 'e22'}]), *TODAY, *v)
    tlw = json.loads((vault / 'Work' / 'People' / 'Sam Lee' / 'timeline.json').read_text(encoding='utf-8')) if code == 0 else {}
    check('a 1:1 with a recorded wrap is held on the timeline, as in the prep',
          ('2026-12-21', 'held') in [(e['period'], e['status']) for e in tlw.get('entries') or []], (tlw, err))
    e28 = next((e for e in tlw.get('entries') or [] if e['period'] == '2026-12-28'), {})
    check('days since held counts a 1:1 held through a wrap', e28.get('days-since-held') == 6, e28)
    runs_p.write_text(keep_runs, encoding='utf-8')
    run('timeline', 'build', '--person', 'Sam Lee', '--calendar', jfile(tmp, 'cal.json', cal), *TODAY, *v)
    code, out, _ = run('timeline', 'build', '--person', 'Bo Chan', *v)
    check('no timeline without timeline: true', code == 1 and 'timeline: true' in out['error'], out)

    rec = vault / 'Work' / 'Cadence' / '1on1-sam' / 'Record.md'
    write(rec, '# 2026\n\n## Goal tracker\n\n## Focus responsibilities\n\nRoles: QA engineer\n\n| Responsibility | From | How often | Since |\n'
          '| F1 Write a test plan for each release | QA engineer C2 | Per event | 2026-11-23 |\n\n' + record(['Plan drafted'], ['[ ] Plan approved', '[x] Pilot moved'],
                                                        ['[ ] Sam: write the runbook', '[ ] Alex: book the room'], '2026-11-30')
          + record(['Kickoff'], ['[ ] Plan approved'], ['[ ] Sam: write the runbook (carried from 2026-11-23)'], '2026-11-23'))
    code, out, err = run('timeline', 'snapshot', '--person', 'Sam Lee', '--dump', str(rec), '--date', '2026-11-25', *v)
    check('a snapshot takes the meeting\'s own date in a weekly occurrence', code == 0 and out['snapshot']['date'] == '2026-11-23', (out, err))
    rec_text = rec.read_text(encoding='utf-8')
    rec.write_text(rec_text + record([], ['[ ] Plan approved'], [], '2026-12-28'), encoding='utf-8')
    code, out, err = run('timeline', 'snapshot', '--person', 'Sam Lee', '--dump', str(rec), *TODAY, *v)
    check('a snapshot without --date skips an occurrence after today (the one a wrap just built)', code == 0 and out['entry'] == '2026-12-02', (out, err))
    rec.write_text(rec_text, encoding='utf-8')
    code, out, err = run('timeline', 'snapshot', '--person', 'Sam Lee', '--dump', str(rec), *v)
    snap = out.get('snapshot') if code == 0 else {}
    check('snapshot goals, criteria, open actions and topics', code == 0 and out['entry'] == '2026-12-02'
          and snap['goals'][0]['criteria-met'] == ['Pilot moved'] and snap['goals'][0]['criteria-open'] == ['Plan approved']
          and len(snap['open-actions']) == 2 and snap['topics'] == ['Growth plan'], (out, err))
    check('snapshot focus responsibilities', snap.get('focus') == [{'id': 'F1', 'text': 'Write a test plan for each release',
                                                                     'from': 'QA engineer C2', 'often': 'Per event', 'since': '2026-11-23'}], snap)

    code, out, _ = run('note', 'add', '--person', 'Sam Lee', '--kind', 'win', '--text', 'Led the incident review', '--source', 'x', *v)
    check('judgment notes need approval', code == 1 and 'approves' in out['error'], out)
    code, out, _ = run('note', 'add', '--person', 'Sam Lee', '--kind', 'time-off', '--text', 'Out 17-18 Dec', '--source', 'calendar',
                       '--date', '2026-12-10', *v)
    check('fact notes written directly', code == 0 and out['note']['id'] == 'N0001', out)
    code, out, _ = run('note', 'add', '--person', 'Sam Lee', '--kind', 'win', '--text', 'Led the incident review well',
                       '--source', '1on1-sam/2026-12-02 Sam', '--source-type', '1on1', '--date', '2026-12-02', '--approved', '--as-written', *v)
    check('approved judgment note', code == 0 and out['note']['as-written'] is True, out)
    code, out, _ = run('note', 'add', '--person', 'Sam Lee', '--kind', 'feedback', '--text', 'Craft: reviews were rushed',
                       '--source', '1on1-sam/2026-11-23 Sam', '--date', '2026-11-23', '--approved', *v)

    code, out, _ = run('flags', '--person', 'Sam Lee', *TODAY, *v)
    fl = {f['flag']: f for f in out['flags']['Sam Lee']} if code == 0 else {}
    check('flags: no gap yet, moves (2 of the last 4 missed)', 'gap' not in fl and 'moves' in fl
          and fl['moves']['evidence'] == ['2026-12-09 not held', '2026-12-14 held (moved)', '2026-12-21 no 1:1'], out)
    code, out, _ = run('flags', '--person', 'Sam Lee', '--today', '2027-01-05', *v)
    fl = {f['flag']: f for f in out['flags']['Sam Lee']} if code == 0 else {}
    check('gap flag after 22 days less 2 off', 'gap' in fl and fl['gap']['text'].startswith('20 days'), out)
    tlp = vault / 'Work' / 'People' / 'Sam Lee' / 'timeline.json'
    data = json.loads(tlp.read_text(encoding='utf-8'))
    s2 = next(e for e in data['entries'] if e['period'] == '2026-11-30')['snapshot']
    held = next(e for e in data['entries'] if e['period'] == '2026-12-14')
    held['snapshot'] = dict(s2, date='2026-12-14', occurrence='2026 > Week of 2026-12-14',
                            goals=[dict(s2['goals'][0], progress=[])])
    tlp.write_text(json.dumps(data), encoding='utf-8')
    code, out, _ = run('flags', '--person', 'Sam Lee', *TODAY, *v)
    names = [f['flag'] for f in out['flags']['Sam Lee']] if code == 0 else []
    check('carried action across three records', 'carried action' in names, out)

    code, out, _ = run('history', '--person', 'Sam Lee', '--entries', '3', *TODAY, *v)
    check('history newest first with notes', code == 0 and [e['period'] for e in out['entries']] == ['2026-12-21', '2026-12-14', '2026-12-07']
          and any(n['kind'] == 'time-off' for n in out['entries'][2]['notes']), out)
    code, out, _ = run('summary', '--person', 'Sam Lee', '--since', '2026-11-01', *TODAY, *v)
    g = out['goals'][0] if code == 0 and out['goals'] else {}
    check('summary goal moves and cadence', g.get('met') == ['Pilot moved'] and out['cadence']['not held'] == 1
          and 'win' in out['notes'], out)
    check('summary roles and focus as context', code == 0 and out['roles'][0]['core'][0]['id'] == 'C2'
          and out['roles'][0]['criteria'][0]['level'] == 'Senior' and out['focus'][0]['id'] == 'F1'
          and out['focus-moves'][0]['added'] == '2026-11-23', out)
    code, out, _ = run('upward', '--since', '2026-11-01', *TODAY, *v)
    sam = out['people'][0] if code == 0 and out['people'] else {}
    check('upward labels 1:1 material sensitive', sam.get('person') == 'Sam Lee'
          and any(n.get('sensitive') for n in sam['notes']), out)

    code, out, _ = run('goals', 'set', '--person', 'Sam Lee', '--goal', 'G1', '--ladder-criteria', 'Leads multi-team work; Mentors',
                       '--sharing', 'manager', *v)
    check('goal metadata', code == 0 and out['metadata']['ladder-criteria'] == ['Leads multi-team work', 'Mentors'], out)
    code, out, _ = run('goals', '--person', 'Sam Lee', '--dump', str(rec), *v)
    check('goals from the record with private metadata', code == 0 and out['goals'][0]['id'] == 'G1'
          and out['goals'][0]['private']['sharing'] == 'manager', out)
    code, out, _ = run('goals', 'set', '--person', 'Sam Lee', '--goal', 'G1', '--sharing', 'everyone', *v)
    check('sharing levels checked', code == 1, out)

    items = [{'area': 'delivery', 'text': 'Shipped the pilot move', 'source': 'library', 'citation': '1on1-sam/2026-12-02 Sam',
              'date': '2026-12-02', 'kind': 'outcome'},
             {'area': 'delivery', 'text': '48 commits this month', 'source': 'tracker', 'citation': 'x', 'date': '2026-12-02',
              'signal': 'activity-count'},
             {'area': 'craft', 'text': 'Faster than Bo', 'source': 'x', 'citation': 'y', 'date': '2026-12-02', 'signal': 'comparison'},
             {'area': 'delivery', 'text': 'Old win', 'source': 'x', 'citation': 'y', 'date': '2026-01-02'},
             {'area': 'delivery', 'text': 'No citation', 'source': 'x', 'date': '2026-12-02'}]
    code, out, err = run('review-prep', '--person', 'Sam Lee', '--since', '2026-11-01', '--items', jfile(tmp, 'it.json', items), *TODAY, *v)
    areas = {a['id']: a for a in out['areas']} if code == 0 else {}
    check('review prep by rubric area, never a rating', code == 0 and out['level'] == 'L3' and out['next-level'] == 'L4'
          and areas['delivery']['current'] == 'Ships scoped work' and areas['delivery']['next'] == 'Leads multi-team work'
          and len(areas['delivery']['evidence']) == 1 and areas['craft']['nothing-found'] is True
          and any('reviews were rushed' in n['text'] for n in areas['craft']['earlier-coaching'])
          and len(out['refused']) == 4 and 'a rating or a score' in out['never'] and 'rating' not in json.dumps(out['areas']), (out, err))
    check('review prep shows roles apart from the rubric', code == 0 and out['context']['roles'][0]['name'] == 'QA engineer'
          and 'never a grade' in out['context']['roles-note'] and out['context']['focus'][0]['id'] == 'F1', out)

    old_tl = write(vault / 'Work' / 'People' / 'Sam Lee' / 'Timeline.md', '---\ntype: people-timeline\n---\n')
    old_team = write(vault / 'Work' / 'People' / 'Team.md', '---\ntype: people-team\n---\n')
    code, out, _ = run('view', *v)
    check('view lists only the pages it wrote', code == 0 and out['rendered'] == ['Sam Lee'] and out['team'] == 'Work/People/Team Overview.md', out)
    tmd = (vault / 'Work' / 'People' / 'Sam Lee' / 'Sam Lee Timeline.md').read_text(encoding='utf-8')
    team = (vault / 'Work' / 'People' / 'Team Overview.md').read_text(encoding='utf-8')
    check('pages have unique names and the kernel\'s frontmatter; old generic pages are removed', not old_tl.exists() and not old_team.exists()
          and re.match(r'---\ntype: people-timeline\ncreated: \S+\nupdated: \S+\ntags: \[type/people-timeline, status/active\]\naliases: \[\]\nperson: ', tmd)
          and team.startswith('---\ntype: people-team\ncreated: '), tmd)
    check('views', code == 0 and 'visibility: private' in tmd and '| 2026-12-09 | not held |' in tmd
          and '[[Sam Lee]]' in team and team.index('## Flags') < team.index('## People'), tmd)
    code, out, _ = run('check', *v)
    check('check passes', code == 0 and out['problems'] == [], out)
    code, out, _ = run('timeline', 'freeze', '--person', 'Sam Lee', '--date', '2026-12-22', *v)
    code2, out2, _ = run('flags', '--person', 'Sam Lee', *TODAY, *v)
    check('frozen timeline keeps everything and stops flagging', code == 0 and out['frozen'] == '2026-12-22'
          and tlp.is_file() and out2['flags']['Sam Lee'] == [], (out, out2))
    write(vault / 'Contacts' / 'Bo Chan.md', '---\nids: [email:bo@example.com]\ntimeline: true\n---\n# Bo\n')
    code, out, _ = run('check', *v)
    check('check finds a timeline person with no 1:1 series', code == 1 and any('Bo Chan' in p for p in out['problems']), out)
    run('view', '--person', 'Bo Chan', *v)
    check('no empty timeline page for someone with no entries', not (vault / 'Work' / 'People' / 'Bo Chan' / 'Bo Chan Timeline.md').exists())
    code, out, _ = run('nope', *v)
    check('usage exit 2', code == 2, code)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'v'
        setup(vault)
        tests(vault, tmp, ['--vault', str(vault)])
    if failures:
        print(f'{len(failures)} failure(s):')
        for f in failures:
            print('  ' + f)
        sys.exit(1)
    print('people-management self-test: all checks passed')


if __name__ == '__main__':
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print(__doc__)
        sys.exit(0)
    main()
