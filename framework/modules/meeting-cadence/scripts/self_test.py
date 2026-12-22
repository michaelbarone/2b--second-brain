"""Self-test for modules/meeting-cadence/scripts: builds a temporary vault and runs cadence.py (with Professional Base's
shared_doc.py for inserts) as an agent would.

Usage: python -E -P modules/meeting-cadence/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHARED = HERE.parents[1] / 'professional-base' / 'scripts' / 'shared_doc.py'
failures = []


def check(name, cond, detail=''):
    if not cond:
        failures.append(f'{name}: {detail}')


def run(*args, script=None):
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(script or HERE / 'cadence.py'), *args],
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
    write(vault / '_2b' / 'lock.json', json.dumps({'enabled': ['personal-crm-relationships', 'professional-base',
                                                               'meeting-library', 'meeting-cadence']}))
    write(vault / '_2b' / 'config' / 'meeting-library.json', json.dumps({'series': [
        {'key': '1on1-sam', 'name': '1:1 with Sam', 'type': '1on1-user-leads', 'visibility': 'shared:sam-pair',
         'match': {'recurring-id': 'rec-sam'}},
        {'key': 'boss', 'name': '1:1 with Ana', 'type': '1on1-other-leads', 'match': {'recurring-id': 'rec-ana'}},
        {'key': 'leads', 'name': 'Leads', 'type': 'standing-group', 'visibility': 'contained:leads', 'match': {'recurring-id': 'rec-leads'}},
        {'key': 'leads-org', 'name': 'Leads organizers', 'type': 'standing-group', 'visibility': 'contained:leads',
         'match': {'recurring-id': 'rec-org'}},
        {'key': 'atlas', 'name': 'Atlas sync', 'type': 'project', 'match': {'title': 'Atlas sync'}},
        {'key': 'retro', 'name': 'Sprint Retro', 'type': 'ceremony', 'visibility': 'contained:team', 'match': {'recurring-id': 'rec-retro'}},
        {'key': 'lunch', 'name': 'Lunch', 'type': 'other', 'match': {'title': 'Lunch'}},
    ], 'user-ids': ['me@example.com']}))
    write(vault / '_2b' / 'config' / 'meeting-cadence.json', json.dumps({
        'series': {
            '1on1-sam': {'cadence': 'weekly', 'people': [{'page': 'Sam Lee', 'role': 'report'}],
                         'record': {'platform': 'local', 'location': 'Work/Cadence/1on1-sam/Record.md'}, 'work-review': True},
            'boss': {'cadence': 'biweekly', 'record': {'platform': 'google-docs', 'location': 'doc1', 'owner': 'other'}, 'metrics': ['mttr']},
            'leads': {'cadence': 'weekly', 'sub-meetings': [{'name': 'Organizers', 'series': 'leads-org', 'focus': 'organizers'}]},
            'atlas': {'cadence': 'weekly', 'project': 'atlas', 'end': '2026-01-01'},
            'retro': {'cadence': 'biweekly', 'kind': 'retro', 'format': ['Went well', 'To improve', 'Ideas'], 'min-window-days': 14},
        },
        'metrics': [{'id': 'mttr', 'name': 'Time to restore'}],
        'work-review': {'tracker': 'jira', 'stale-days': 5},
    }))
    write(vault / 'Contacts' / 'Me.md', '---\nself: true\nids: [email:me@example.com]\nreports: ["[[Sam Lee]]"]\n---\n# Me\n')
    write(vault / 'Contacts' / 'Sam Lee.md', '---\nids: [email:sam@example.com]\nmanager: "[[Me]]"\n---\n# Sam\n')
    write(vault / 'Work' / 'Meetings' / 'index.json', json.dumps({'meetings': [
        {'meeting': '1on1-sam/2026-12-14 Sam', 'series': '1on1-sam', 'start': '2026-12-14T10:00', 'status': 'summarized'},
        {'meeting': 'leads/2026-12-10 Leads', 'series': 'leads', 'start': '2026-12-10T09:00', 'status': 'summarized'},
        {'meeting': 'leads-org/2026-12-17 Org', 'series': 'leads-org', 'start': '2026-12-17T09:00', 'status': 'summarized'},
    ], 'rejected': []}))


def plan_tests(vault, tmp, v):
    cal = [{'title': 'Sam / Me', 'start': '2026-12-21T10:00', 'end': '2026-12-21T10:30', 'recurring-id': 'rec-sam', 'event-id': 'e1'},
           {'title': 'Leads org', 'start': '2026-12-21T13:00', 'end': '2026-12-21T13:45', 'recurring-id': 'rec-org'},
           {'title': 'Lunch', 'start': '2026-12-21T12:00'},
           {'title': 'Other day', 'start': '2026-12-22T10:00', 'recurring-id': 'rec-sam'}]
    calf = jfile(tmp, 'cal.json', cal)
    code, out, err = run('plan', '--calendar', calf, '--date', '2026-12-21', *v)
    ms = out['meetings'] if code == 0 else []
    check('plan finds series meetings', code == 0 and [m['series'] for m in ms] == ['1on1-sam', 'leads'], (out, err))
    if len(ms) != 2:
        return
    sam, org = ms
    check('plan occurrence and window', sam['occurrence'] == 'Week of 2026-12-21' and sam['window']['from'] == '2026-12-14'
          and sam['last-wrapped'] is False, sam)
    check('plan triggers', sam['triggers'] == {'check': '2026-12-21T09:45:00', 'wrap': '2026-12-21T11:00:00'}, sam)
    check('plan sub-meeting and chain', org['sub-meeting']['focus'] == 'organizers'
          and set(org['chain']) == {'leads/2026-12-10 Leads', 'leads-org/2026-12-17 Org'}, org)
    check('plan skips other', any(s['title'] == 'Lunch' and s['reason'] == 'no prep for this series' for s in out['skipped']), out['skipped'])
    run('run', 'record', '--series', '1on1-sam', '--kind', 'wrap', '--occurrence', '2026-12-14', *v)
    code, out, _ = run('plan', '--calendar', calf, '--date', '2026-12-21', '--series', '1on1-sam', *v)
    check('plan sees the wrap', code == 0 and out['meetings'][0]['last-wrapped'] is True, out)
    code, out, _ = run('plan', '--calendar', calf, '--date', '2026-12-16', '--next-week', *v)
    check('plan next week', code == 0 and len(out['meetings']) == 3 and out['days'][0] == '2026-12-21', out)


def record_tests(vault, tmp, v):
    rec = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Record.md', '---\ntype: record\n---\n')
    code, out, err = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec),
                         '--out', str(Path(tmp) / 'y.md'), *v)
    check('year comes first', code == 0 and out['step'] == 'year' and out['place'] == {'mode': 'end', 'path': None}, (out, err))
    code, out, err = run('insert', str(rec), '--outline', str(Path(tmp) / 'y.md'), '--end', '--allowed', '2026', *v, script=SHARED)
    check('year inserted', code == 0 and '# 2026\n\n## Goal tracker' in rec.read_text(encoding='utf-8'), (out, err))
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec),
                       '--out', str(Path(tmp) / 'o.md'), *v)
    check('first occurrence after the tracker', code == 0 and out['step'] == 'occurrence'
          and out['place'] == {'mode': 'after', 'path': '2026 > Goal tracker'} and out['allowed'] == ['2026']
          and '## Work review' in out['outline'] and out['carried'] == {}, out)
    run('insert', str(rec), '--outline', str(Path(tmp) / 'o.md'), '--after', '2026 > Goal tracker', '--allowed', '2026', *v, script=SHARED)
    text = rec.read_text(encoding='utf-8')
    text = text.replace('### Their topics\n', '### Their topics\n\n- Promotion timeline\n- [x] Laptop\n')
    text = text.replace('### My topics\n', '### My topics\n\n- On-call load\n')
    text = text.replace('### Goals\n', '### Goals\n\n- G01 Lead the migration (status: on-track; target: 2027-03-31)\n'
                                       '- G02 Mentor Bo (status: done)\n')
    text = text.replace('### Action items\n', '### Action items\n\n- Sam: draft the plan\n- [x] Me: approve leave\n')
    rec.write_text(text, encoding='utf-8')
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec),
                       '--out', str(Path(tmp) / 'o2.md'), *v)
    check('carry goals and open items', code == 0 and out['carried'] == {
        'Goals': ['G01 Lead the migration (status: on-track; target: 2027-03-31) (carried from 2026-12-14)'],
        'Action items': ['Sam: draft the plan (carried from 2026-12-14)']}
          and out['place'] == {'mode': 'before', 'path': '2026 > Week of 2026-12-14'}
          and '2026 > Week of 2026-12-21 > My topics' in out['write-allowed']
          and '2026 > Week of 2026-12-21 > Their topics' not in out['write-allowed'], out)
    code, out, err = run('insert', str(rec), '--outline', str(Path(tmp) / 'o2.md'), '--before', '2026 > Week of 2026-12-14',
                         '--allowed', '2026', *v, script=SHARED)
    text = rec.read_text(encoding='utf-8')
    check('new occurrence first', code == 0 and text.index('Week of 2026-12-21') < text.index('Week of 2026-12-14'), (out, err))
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-23', '--dump', str(rec), *v)
    check('same week exists', code == 0 and out['step'] == 'exists', out)

    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), *v)
    check('carry lists open topics', code == 0 and [(t['n'], t['text']) for t in out['topics']] ==
          [(1, 'Promotion timeline'), (2, 'On-call load')], out)
    dec = jfile(tmp, 'dec.json', [{'n': 1, 'outcome': 'partly', 'text': 'Promotion: confirm the review date'},
                                  {'n': 2, 'outcome': 'not'}])
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--decisions', dec,
                       '--next', '2026-12-21', '--out', str(Path(tmp) / 'c.md'), *v)
    check('carry decisions', code == 0 and out['content'] == [
        '- Promotion: confirm the review date (follow-up from 2026-12-14) (from their topics)',
        '- On-call load (carried from 2026-12-14)'] and out['section'] == '2026 > Week of 2026-12-21 > My topics', out)
    code, out, err = run('next', str(rec), '--section', '2026 > Week of 2026-12-21 > My topics', '--content', str(Path(tmp) / 'c.md'),
                         '--allowed', '2026 > Week of 2026-12-21 > My topics', *v, script=SHARED)
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--missed', '--next', '2026-12-21', *v)
    check('carry keeps existing and skips repeats', code == 0 and out['added'] == ['Promotion timeline (carried from 2026-12-14) (from their topics)']
          and len(out['content']) == 3, out)
    bad = jfile(tmp, 'bad.json', [{'n': 1, 'outcome': 'partly'}])
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--decisions', bad, '--next', '2026-12-21', *v)
    check('partly needs text', code == 1, out)

    text = rec.read_text(encoding='utf-8').replace('- G01 Lead the migration (status: on-track; target: 2027-03-31) (carried from 2026-12-14)',
                                                   '- G01 Lead the migration (status: at-risk; target: 2027-03-31)')
    rec.write_text(text, encoding='utf-8')
    code, out, _ = run('goals', '--series', '1on1-sam', '--dump', str(rec), *v)
    check('goal tracker', code == 0 and out['content'] == [
        '- G01 · Lead the migration · set 2026-12-14 · target 2027-03-31 · at-risk · last discussed 2026-12-21',
        '- G02 · Mentor Bo · set 2026-12-14 · done · last discussed 2026-12-14 · closed 2026-12-14']
          and out['section'] == '2026 > Goal tracker', out)

    retro = write(vault / 'Work' / 'Cadence' / 'retro' / 'Record.md', '---\ntype: record\n---\n')
    code, out, _ = run('occurrence', '--series', 'retro', '--date', '2026-12-18', '--dump', str(retro), *v)
    check('retro columns', code == 0 and out['outline'][:3] == ['# 2026-12-18', '', '## Action review']
          and '## To improve' in out['outline'] and out['allowed'] == ['2026-12-18'], out)
    code, out, _ = run('occurrence', '--series', 'leads', '--date', '2026-12-18', *v)
    check('standing group keeps no record', code == 1, out)
    code, out, _ = run('occurrence', '--series', 'boss', '--date', '2026-12-18', *v)
    check('other person\'s document refused', code == 1 and 'section map' in out['error'], out)
    code, out, _ = run('occurrence', '--series', 'lunch', '--date', '2026-12-18', *v)
    check('type without prep refused', code == 1, out)


def map_tests(vault, tmp, v):
    doc = write(vault / 'Work' / 'boss-doc.md', '# 2026\n\n## Week of 2026-12-07\n\n### Questions\n\n- q\n\n### My answers\n\n'
                                                '### Notes\n\n## Week of 2026-12-14\n\n### Questions\n\n### My answers\n\n### Notes\n')
    code, out, _ = run('section-map', 'propose', '--series', 'boss', '--dump', str(doc), *v)
    owners = {s['path']: s['owner'] for s in out['sections']} if code == 0 else {}
    check('map propose', owners.get('<year> > <occurrence> > My answers') == 'user'
          and owners.get('<year> > <occurrence> > Questions') == 'other', out)
    code, out, _ = run('section-map', 'check', '--series', 'boss', '--dump', str(doc), *v)
    check('map check without a map', code == 1, out)
    m = jfile(tmp, 'map.json', {'paths': owners})
    code, out, _ = run('section-map', 'save', '--series', 'boss', '--dump', str(doc), '--map', m, *v)
    check('map save', code == 0 and out['user-sections'] == ['<year> > <occurrence> > My answers'], out)
    code, out, _ = run('section-map', 'check', '--series', 'boss', '--dump', str(doc), *v)
    check('map check matches', code == 0 and out['allowed'] == ['2026 > Week of 2026-12-07 > My answers', '2026 > Week of 2026-12-14 > My answers']
          and out['newest-occurrence'] == '2026 > Week of 2026-12-14', out)
    doc.write_text(doc.read_text(encoding='utf-8') + '\n### Surprise\n', encoding='utf-8')
    code, out, _ = run('section-map', 'check', '--series', 'boss', '--dump', str(doc), *v)
    check('map check refuses a changed layout', code == 1 and out['status'] == 'changed', out)


def other_tests(vault, tmp, v):
    items = [{'key': 'A-1', 'title': 'Login bug', 'status': 'In Progress', 'status-category': 'in-progress', 'priority': 'High', 'days-in-status': 7},
             {'key': 'A-2', 'title': 'Old idea', 'status': 'Backlog', 'status-category': 'todo', 'priority': 'On hold', 'days-in-status': 40},
             {'key': 'A-3', 'title': 'Crash', 'status': 'In Progress', 'status-category': 'in-progress', 'priority': 'Blocker',
              'days-in-status': 1, 'blocked': True},
             {'key': 'A-4', 'title': 'Shipped', 'status': 'Done', 'status-category': 'done', 'priority': 'Medium', 'resolved': '2026-12-16'},
             {'key': 'A-5', 'title': 'Ancient', 'status': 'Done', 'status-category': 'done', 'priority': 'Low', 'resolved': '2026-11-01'}]
    code, out, _ = run('work-review', '--series', '1on1-sam', '--items', jfile(tmp, 'wr.json', items), '--since', '2026-12-14', *v)
    check('work review', code == 0 and out['content'] == [
        'In progress:', '- [P0] A-3 Crash — In Progress, 1d · blocked', '- [P2] A-1 Login bug — In Progress, 7d · stale',
        'To do:', '- [P6] A-2 Old idea — Backlog, 40d',
        'Done since last time:', '- [P3] A-4 Shipped — Done · done since last time']
          and out['flags'] == {'blocked': 1, 'stale': 1, 'done-since': 1}, out)

    b = write(Path(tmp) / 'b.md', 'Notes for the meeting.\n')
    code, out, _ = run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b), *v)
    code, out, _ = run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b), *v)
    p = vault / 'Work' / 'Briefings' / '2026-12-21' / '1on1-sam.md'
    check('briefing saved and refreshed', code == 0 and out['refreshed'] == 1 and 'visibility: private' in p.read_text(encoding='utf-8'), out)
    run('run', 'record', '--series', '1on1-sam', '--kind', 'prep', '--occurrence', '2026-12-21', *v)
    code, out, _ = run('run', 'last', '--series', '1on1-sam', *v)
    check('unwrapped after prep', code == 0 and out['unwrapped'] is True, out)

    code, out, _ = run('topics', 'add', '--series', 'retro', '--file', jfile(tmp, 't0.json', {'title': 'X', 'source-visibility': 'private'}), *v)
    check('private topic needs raise-as', code == 1, out)
    code, out, _ = run('topics', 'add', '--series', 'retro', '--file', jfile(tmp, 't1.json', {'title': 'X', 'source-visibility': 'contained:leads',
                                                                                              'raise-as': 'y'}), *v)
    check('contained topic refused', code == 1 and 'standing group' in out['error'], out)
    code, out, _ = run('topics', 'add', '--series', 'retro', '--date', '2026-12-01', '--file', jfile(tmp, 't2.json', {
        'title': 'Flaky deploys', 'column': 'To improve', 'source-visibility': 'shared:sam-pair',
        'raise-as': 'Deploys have been failing intermittently'}), *v)
    check('topic added', code == 0 and out['topic']['id'] == 'T001', out)
    run('topics', 'event', '--series', 'retro', '--id', 'T001', '--kind', 'raised', '--date', '2026-12-10', *v)
    run('topics', 'action', '--series', 'retro', '--id', 'T001', '--owner', 'Sam Lee', '--text', 'Add retries', '--due', '2027-01-05', *v)
    code, out, _ = run('topics', 'action-set', '--series', 'retro', '--id', 'T001', '--n', '1', '--status', 'done', *v)
    check('last action done looks done', code == 0 and out['topic']['status'] == 'looks-done', out)
    code, out, _ = run('topics', 'list', '--series', 'retro', *v)
    t = out['topics'][0] if code == 0 and out['topics'] else {}
    check('topic list', t.get('times-raised') == 2 and t.get('first-raised') == '2026-12-01' and t.get('open-actions') == 0, out)
    code, out, _ = run('topics', 'list', '--series', '1on1-sam', *v)
    check('topics only for ceremonies', code == 1, out)

    code, out, _ = run('project', 'close', '--series', 'atlas', *v)
    check('project close', code == 0 and out['series-to-close'] == ['atlas'] and out['end-passed'] is True
          and out['page'] == 'Work/Cadence/atlas/project.md', out)

    review_tests(vault, tmp, v)
    code, out, _ = run('guide')
    check('guide', code == 0 and out['version'] >= 1 and any('Their topics' in x for x in out['content']), out)
    code, out, _ = run('check', *v)
    check('check passes', code == 0 and out['problems'] == [], out)
    cfg_p = vault / '_2b' / 'config' / 'meeting-cadence.json'
    cfg = json.loads(cfg_p.read_text(encoding='utf-8'))
    cfg['series']['ghost'] = {'cadence': 'weekly'}
    cfg['series']['retro']['people'] = [{'page': 'Nobody', 'role': 'member'}]
    cfg_p.write_text(json.dumps(cfg), encoding='utf-8')
    code, out, _ = run('check', *v)
    check('check finds problems', code == 1 and any('ghost' in p for p in out['problems']) and any('Nobody' in p for p in out['problems']), out)
    code, out, _ = run('nope', *v)
    check('usage exit 2', code == 2, code)


def review_tests(vault, tmp, v):
    props = [{'kind': 'tracker-item', 'series': '1on1-sam', 'meeting': '1on1-sam/2026-12-14 Sam', 'citation': '1:1 with Sam 2026-12-14',
              'date': '2026-12-14', 'change': {'text': 'todo: send Sam the rubric'}, 'why': 'Said at 1:1 with Sam 2026-12-14',
              'visibility': 'shared:sam-pair'},
             {'kind': 'record-update', 'series': '1on1-sam', 'date': '2026-12-14', 'citation': '1:1 with Sam 2026-12-14',
              'change': {'text': 'Sam: draft the plan', 'target': '2026 > Week of 2026-12-14 > Action items'}, 'why': 'From the summary'},
             {'kind': 'message-draft', 'series': 'leads', 'date': '2026-12-10', 'citation': 'Leads 2026-12-10',
              'change': {'text': 'Recap to the group'}, 'why': 'messages: recap'}]
    code, out, err = run('review', 'add', '--file', jfile(tmp, 'rv.json', props), *v)
    check('review add', code == 0 and out['added'] == ['R001', 'R002', 'R003'] and out['pending'] == 3, (out, err))
    code, out, _ = run('review', 'add', '--file', jfile(tmp, 'rv.json', props[:1]), *v)
    check('review skips a repeat', code == 0 and out['added'] == [] and len(out['skipped']) == 1, out)
    code, out, _ = run('review', 'add', '--file', jfile(tmp, 'rv2.json', [{'kind': 'nonsense', 'change': {'text': 'x'}, 'why': 'y'}]), *v)
    check('review refuses unknown kinds', code == 1, out)
    md = (vault / 'Work' / 'Cadence' / 'Wrap Review.md').read_text(encoding='utf-8')
    check('review file', '## 1:1 with Sam 2026-12-14' in md and '1. **tracker-item**' in md and 'approve 1, 3' in md, md)
    code, out, _ = run('review', 'decide', '--approve', '1', '--dismiss', '3', *v)
    check('review decide', code == 0 and [e['id'] for e in out['apply']] == ['R001'] and out['dismissed'] == ['R003'], out)
    code, out, _ = run('review', 'decide', '--done', '1', *v)
    check('review done', code == 0 and out['done'] == ['R001'], out)
    write(vault / 'Work' / 'Meetings' / 'index.json', json.dumps({'meetings': [
        {'meeting': 'a', 'series': '1on1-sam', 'start': '2026-12-21T10:00', 'status': 'summarized'},
        {'meeting': 'b', 'series': '1on1-sam', 'start': '2026-12-28T10:00', 'status': 'summarized'}], 'rejected': []}))
    for i in range(3):
        code, out, _ = run('review', 'clean', *v)
    check('stale and cleanup after three reviews', code == 0 and out['stale'] == ['R002'] and out['propose-cleanup'] == ['R002'], out)
    md = (vault / 'Work' / 'Cadence' / 'Wrap Review.md').read_text(encoding='utf-8')
    check('review file flags cleanup', 'dismiss or archive?' in md, md)
    code, out, _ = run('review', 'archive', '--ids', '2', *v)
    arch = json.loads((vault / 'Work' / 'Cadence' / 'wrap-review-archive.json').read_text(encoding='utf-8'))
    check('review archive', code == 0 and out['archived'] == ['R002'] and arch['entries'][0]['id'] == 'R002', out)
    run('review', 'add', '--file', jfile(tmp, 'rv3.json', [dict(props[2], change={'text': 'Another recap'})]), *v)
    code, out, _ = run('review', 'clean', '--file', jfile(tmp, 'cl.json', [{'id': 'R004', 'reason': 'already sent in chat'}]), *v)
    check('review clean self-resolved', code == 0 and out['cleared'] == ['R004'] and out['pending'] == 0, out)
    code, out, _ = run('review', 'clear', '--all', *v)
    check('clear all needs yes', code == 1, out)
    code, out, _ = run('review', 'clear', *v)
    check('review clear decided', code == 0 and out['removed'] == 3, out)
    code, out, _ = run('review', 'list', '--all', *v)
    check('review list', code == 0 and out['entries'] == [] and out['auto-add-tracker-items'] is False, out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'v'
        setup(vault)
        v = ['--vault', str(vault)]
        plan_tests(vault, tmp, v)
        record_tests(vault, tmp, v)
        map_tests(vault, tmp, v)
        other_tests(vault, tmp, v)
    if failures:
        print(f'{len(failures)} failure(s):')
        for f in failures:
            print('  ' + f)
        sys.exit(1)
    print('meeting-cadence self-test: all checks passed')


if __name__ == '__main__':
    main()
