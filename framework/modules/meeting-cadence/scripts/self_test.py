"""Self-test for modules/meeting-cadence/scripts: builds a temporary vault and runs cadence.py (with Professional Base's
shared_doc.py for inserts) as an agent would.

Usage: python -E -P modules/meeting-cadence/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, re, subprocess, sys, tempfile
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHARED = HERE.parents[1] / 'professional-base' / 'scripts' / 'shared_doc.py'
LIBRARY = HERE.parents[1] / 'meeting-library' / 'scripts' / 'library.py'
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
        {'key': 'demo', 'name': 'Demo day', 'type': 'ceremony', 'match': {'recurring-id': 'rec-demo'}},
        {'key': 'sync', 'name': 'Team sync', 'type': 'ceremony', 'match': {'recurring-id': 'rec-sync'}},
    ], 'user-ids': ['me@example.com']}))
    write(vault / '_2b' / 'config' / 'meeting-cadence.json', json.dumps({
        'series': {
            '1on1-sam': {'cadence': 'weekly', 'people': [{'page': 'Sam Lee', 'role': 'report'}],
                         'record': {'platform': 'local', 'location': 'Work/Cadence/1on1-sam/Record.md'}, 'work-review': True},
            'boss': {'cadence': 'biweekly', 'record': {'platform': 'google-docs', 'location': 'doc1', 'owner': 'other'}, 'metrics': ['mttr']},
            'leads': {'cadence': 'weekly', 'sub-meetings': [{'name': 'Organizers', 'series': 'leads-org', 'focus': 'organizers'}]},
            'atlas': {'cadence': 'weekly', 'project': 'atlas', 'end': '2026-01-01'},
            'retro': {'cadence': 'biweekly', 'kind': 'retro', 'format': ['Went well', 'To improve', 'Ideas'], 'min-window-days': 14},
            'demo': {'cadence': 'biweekly', 'kind': 'custom', 'format': ['Demos', 'Questions']},
            'sync': {'cadence': 'weekly', 'kind': 'custom', 'record': {'platform': 'none'}},
        },
        'metrics': [{'id': 'mttr', 'name': 'Time to restore'}],
        'work-review': {'tracker': 'the tracker', 'stale-days': 5, 'link-projects': ['ATL'],
                        'key-url': 'https://tracker.example/browse/{key}'},
    }))
    write(vault / 'Contacts' / 'Alex Rivera.md', '---\nself: true\nids: [email:me@example.com]\nreports: ["[[Sam Lee]]"]\n---\n# Alex\n')
    write(vault / 'Contacts' / 'Sam Lee.md', '---\nids: [email:sam@example.com]\nmanager: "[[Alex Rivera]]"\n---\n# Sam\n')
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
    check('plan triggers carry the UTC offset', sam['triggers']['check'][:19] == '2026-12-21T09:45:00' and sam['triggers']['wrap'][:19] == '2026-12-21T11:00:00'
          and all(re.search(r'[+-]\d\d:\d\d$', t) for t in sam['triggers'].values()), sam)
    check('plan sub-meeting and chain', org['sub-meeting']['focus'] == 'organizers'
          and set(org['chain']) == {'leads/2026-12-10 Leads', 'leads-org/2026-12-17 Org'}, org)
    check('plan skips other', any(s['title'] == 'Lunch' and s['reason'] == 'no prep for this series' for s in out['skipped']), out['skipped'])
    run('run', 'record', '--series', '1on1-sam', '--kind', 'wrap', '--occurrence', '2026-12-14', *v)
    code, out, _ = run('plan', '--calendar', calf, '--date', '2026-12-21', '--series', '1on1-sam', *v)
    check('plan sees the wrap', code == 0 and out['meetings'][0]['last-wrapped'] is True, out)
    code, out, _ = run('plan', '--calendar', calf, '--date', '2026-12-16', '--next-week', *v)
    check('plan next week', code == 0 and len(out['meetings']) == 3 and out['days'][0] == '2026-12-21', out)
    cal2 = cal + [{'title': 'Company holiday', 'start': '2026-12-22', 'kind': 'holiday'},
                  {'title': 'New year', 'start': '2027-01-01', 'kind': 'holiday'},
                  {'title': 'Far away', 'start': '2027-03-01', 'kind': 'holiday'},
                  {'title': 'Sam / Me', 'start': '2026-12-23T10:00', 'recurring-id': 'rec-sam',
                   'attendees': ['sam@example.com', 'me@example.com', 'dana@example.com']}]
    code, out, _ = run('plan', '--calendar', jfile(tmp, 'cal2.json', cal2), '--date', '2026-12-16', '--next-week', *v)
    check('plan: a holiday on the calendar is a day off', code == 0 and out['days-off'] == ['2026-12-22'] and len(out['meetings']) == 3
          and any(x['reason'] == 'day off on the calendar' for x in out['skipped']), out)
    check('plan: holidays within four weeks not yet listed, and attendees without a page',
          out.get('holidays-new') == ['2026-12-22', '2027-01-01']
          and out.get('attendees-without-page') == [{'attendee': 'dana@example.com', 'meetings': ['Sam / Me']}], out)
    code, out, _ = run('plan', '--calendar', jfile(tmp, 'cal5.json', cal + [
        {'title': 'Coffee with a recruiter', 'start': '2026-12-21T16:00', 'attendees': ['me@example.com', 'rec@example.com']}]),
        '--now', '2026-12-21', *v)
    check('plan --now, and attendees of personal events aren\'t offered pages', code == 0 and out['days'] == ['2026-12-21']
          and not any(a['attendee'] == 'rec@example.com' for a in out.get('attendees-without-page') or []), out)
    code, out, _ = run('plan', '--calendar', calf, '--week-of', '2026-12-23', *v)
    check('plan --week-of: the week holding the date', code == 0 and out['days'][0] == '2026-12-21' and len(out['days']) == 7
          and len(out['meetings']) == 3, out)
    cal3 = cal + [{'title': 'Dentist', 'start': '2026-12-21T15:00', 'event-id': 'den1'}]
    ask = lambda o: next((s.get('ask') for s in o.get('skipped') or [] if s['title'] == 'Dentist'), 'missing')  # noqa: E731
    code, out, _ = run('plan', '--calendar', jfile(tmp, 'cal3.json', cal3), '--date', '2026-12-21', *v)
    check('plan: an unmatched event is offered', code == 0 and ask(out) is True, out)
    run('offered', '--event-id', 'den1', '--title', 'Dentist', '--answer', 'skip', *v, script=LIBRARY)
    code, out, _ = run('plan', '--calendar', jfile(tmp, 'cal3.json', cal3), '--date', '2026-12-21', *v)
    check('plan: an event offered before is not offered again', code == 0 and ask(out) is False, out)
    code, out, err = run('run', 'record', '--series', '1on1-sam', '--kind', 'wrap', '--occurrence', 'Week of 2026-12-14',
                         '--held', '2026-12-16', *v)
    check('run record keeps the held date', code == 0 and out['recorded'].get('held') == '2026-12-16', (out, err))
    code, out, _ = run('plan', '--calendar', calf, '--date', '2026-12-21', '--series', '1on1-sam', *v)
    m = (out.get('meetings') or [{}])[0]
    check('plan: last held is the wrap\'s held date, not its Monday', code == 0 and m.get('window', {}).get('last-held') == '2026-12-16'
          and m.get('last-wrapped') is True, out)


def record_tests(vault, tmp, v):
    rec = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Record.md', '---\ntype: record\n---\n')
    code, out, err = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec),
                         '--out', str(Path(tmp) / 'y.md'), *v)
    check('year comes first', code == 0 and out['step'] == 'year' and out['place'] == {'mode': 'end', 'path': None}, (out, err))
    code, out, err = run('insert', str(rec), '--outline', str(Path(tmp) / 'y.md'), '--end', '--allowed', '2026', *v, script=SHARED)
    check('year inserted', code == 0 and '# 2026\n\n## Goal tracker' in rec.read_text(encoding='utf-8'), (out, err))
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec),
                       '--out', str(Path(tmp) / 'o.md'), *v)
    check('first occurrence after the tracker, with named topics and a placeholder goal', code == 0 and out['step'] == 'occurrence'
          and out['place'] == {'mode': 'after', 'path': '2026 > Goal tracker'} and out['allowed'] == ['2026']
          and "## Sam's topics" in out['outline'] and "## Alex's topics" in out['outline'] and '## Work review' in out['outline']
          and out['carried'].get('Goals', [''])[0] == 'Goal G1: (set a new goal together)', out)
    run('insert', str(rec), '--outline', str(Path(tmp) / 'o.md'), '--after', '2026 > Goal tracker', '--allowed', '2026', *v, script=SHARED)
    text = rec.read_text(encoding='utf-8')
    text = text.replace("### Sam's topics\n", "### Sam's topics\n\n- Promotion timeline\n- [x] Laptop\n")
    text = text.replace("### Alex's topics\n", "### Alex's topics\n\n- On-call load\n")
    goals = ('Goal G1: Lead the migration to the new platform\n'
             'Set: 2026-12-14 \u00b7 Target: 2027-03-31 \u00b7 Status: On track\n'
             'Progress this week:\n- Kickoff held\n'
             'Success criteria:\n- [ ] Plan approved by the team\n- [x] Pilot service moved\n- ~~Runbook written~~\n'
             '- \u2705 Owners named (done week of 2026-12-07)\n- \u21ba Old wording (changed 2026-12-14: scope cut)\n- [ ] Two services moved\n'
             'Goal: Mentor a new hire\nSet: 2026-12-14 \u00b7 Target: TBD \u00b7 Status: Done\nSuccess criteria:\nProgress this week:\n')
    text = re.sub(r'### Goals\n\n(.*?)(?=### Action items)', lambda m: '### Goals\n\n' + goals + '\n', text, flags=re.S)
    text = text.replace('### Action items\n', '### Action items\n\n- [ ] Sam: draft the plan for ATL-12\n- [x] Alex: approve leave\n')
    rec.write_text(text, encoding='utf-8')
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec),
                       '--out', str(Path(tmp) / 'o2.md'), *v)
    check('carry goal blocks and open items', code == 0 and out['carried'] == {
        'Goals': ['Goal G1: Lead the migration to the new platform',
                  'Set: 2026-12-14 \u00b7 Target: 2027-03-31 \u00b7 Status: On track', 'Success criteria:',
                  '- [ ] Plan approved by the team', '- \u2705 Pilot service moved (done week of 2026-12-14)',
                  '- \u2705 Runbook written (done week of 2026-12-14)', '- \u2705 Owners named (done week of 2026-12-07)',
                  '- [ ] Two services moved', '', 'Progress this week:'],
        'Action items': ['- [ ] Sam: draft the plan for [ATL-12](https://tracker.example/browse/ATL-12) (carried from 2026-12-14)']}
          and out['place'] == {'mode': 'before', 'path': '2026 > Week of 2026-12-14'}
          and "2026 > Week of 2026-12-21 > Alex's topics" in out['write-allowed']
          and "2026 > Week of 2026-12-21 > Sam's topics" not in out['write-allowed'], out)
    code, out, err = run('insert', str(rec), '--outline', str(Path(tmp) / 'o2.md'), '--before', '2026 > Week of 2026-12-14',
                         '--allowed', '2026', *v, script=SHARED)
    text = rec.read_text(encoding='utf-8')
    check('new occurrence first, criteria as checkboxes', code == 0 and text.index('Week of 2026-12-21') < text.index('Week of 2026-12-14')
          and '- [ ] Plan approved by the team' in text, (out, err))
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-23', '--dump', str(rec), *v)
    check('same week exists', code == 0 and out['step'] == 'exists', out)

    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), *v)
    check('carry lists open topics', code == 0 and [(t['n'], t['text']) for t in out['topics']] ==
          [(1, 'Promotion timeline'), (2, 'On-call load')], out)
    check('carry names the topic headings', code == 0 and {t['heading'] for t in out['topics']} <= {"Sam's topics", "Alex's topics"}, out)
    dec = jfile(tmp, 'dec.json', [{'n': 1, 'outcome': 'partly', 'text': 'Promotion: confirm the review date'},
                                  {'n': 2, 'outcome': 'not'}])
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--decisions', dec,
                       '--next', '2026-12-21', '--out', str(Path(tmp) / 'c.md'), *v)
    check('carry decisions', code == 0 and out['content'] == [
        '- Promotion: confirm the review date (follow-up from 2026-12-14) (from their topics)',
        '- On-call load (carried from 2026-12-14)'] and out['section'] == "2026 > Week of 2026-12-21 > Alex's topics", out)
    code, out, err = run('next', str(rec), '--section', "2026 > Week of 2026-12-21 > Alex's topics", '--content', str(Path(tmp) / 'c.md'),
                         '--allowed', "2026 > Week of 2026-12-21 > Alex's topics", *v, script=SHARED)
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--missed', '--next', '2026-12-21', *v)
    check('carry keeps existing and skips repeats', code == 0 and out['added'] == ['Promotion timeline (carried from 2026-12-14) (from their topics)']
          and len(out['content']) == 3, out)
    bad = jfile(tmp, 'bad.json', [{'n': 1, 'outcome': 'partly'}])
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-12-14', '--dump', str(rec), '--decisions', bad, '--next', '2026-12-21', *v)
    check('partly needs text', code == 1, out)

    # the goal tracker: a carried goal isn't "discussed" until it has progress, a status change or a criteria change
    code, out, _ = run('goals', '--series', '1on1-sam', '--dump', str(rec), *v)
    rows = {r['id']: r for r in out['goals']} if code == 0 else {}
    check('goal tracker last discussed ignores plain carries', rows.get('G1', {}).get('last') == '2026-12-14'
          and rows.get('G2', {}).get('closed') == '2026-12-14' and rows.get('G2', {}).get('id-assigned') is True
          and out['content'][0].startswith('| Goal |') and '[2026-12-14](#Week%20of%202026-12-14)' in out['content'][1], out)
    upd = jfile(tmp, 'gu.json', {'goal': 'G1', 'status': 'at risk', 'progress': ['Waiting on budget'],
                                 'criteria-done': ['Plan approved by the team'],
                                 'criteria-change': [{'from': 'Two services moved', 'to': 'Three services moved', 'why': 'more in scope'}]})
    code, out, err = run('goal-apply', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec), '--file', upd,
                         '--out', str(Path(tmp) / 'g.md'), *v)
    check('goal-apply', code == 0 and 'Set: 2026-12-14 \u00b7 Target: 2027-03-31 \u00b7 Status: At risk' in out['content']
          and '- \u2705 Plan approved by the team' in out['content']
          and '- \u21ba Two services moved (changed 2026-12-21: more in scope)' in out['content']
          and out['content'][out['content'].index('- \u21ba Two services moved (changed 2026-12-21: more in scope)') + 1] == '- [ ] Three services moved'
          and '- Waiting on budget' in out['content'], (out, err))
    check('goal-apply output keeps a blank line before Progress this week', code == 0
          and out['content'][out['content'].index('Progress this week:') - 1] == '', out)
    run('next', str(rec), '--section', out['section'] if code == 0 else 'x', '--content', str(Path(tmp) / 'g.md'),
        '--allowed', '2026 > Week of 2026-12-21 > Goals', *v, script=SHARED)
    code, out, _ = run('goals', '--series', '1on1-sam', '--dump', str(rec), *v)
    rows = {r['id']: r for r in out['goals']} if code == 0 else {}
    check('goal tracker after progress', rows.get('G1', {}).get('last') == '2026-12-21' and rows['G1']['status'] == 'At risk'
          and 'at risk' in rows['G1']['flags'] and 'Plan approved by the team' in rows['G1']['criteria-met'], out)
    for bad_u, why in (({'goal': 'G1', 'criteria-change': [{'from': 'No such thing', 'to': 'x', 'why': 'y'}]}, 'unknown from'),
                       ({'goal': 'G1', 'criteria-change': [{'from': 'Three services moved', 'to': 'x'}]}, 'no why'),
                       ({'goal': 'G9', 'progress': ['x']}, 'unknown goal'), ({'goal': 'G1', 'status': 'Complete'}, 'unknown status')):
        code, out, _ = run('goal-apply', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec),
                           '--file', jfile(tmp, 'gb.json', bad_u), *v)
        check(f'goal-apply refuses {why}', code == 1, out)
    code, out, _ = run('review', 'add', '--file', jfile(tmp, 'gr.json', {'kind': 'goal-update', 'change': {
        'text': 'G1 criteria', 'goal': 'G1', 'criteria-change': [{'from': 'a', 'to': 'b'}]}, 'why': 'said in the 1:1'}), *v)
    check('review refuses a criteria change without why', code == 1, out)

    # tick state from an export, and uncarry
    exp = write(Path(tmp) / 'export.md', '# 2026\n\n## Week of 2026-12-21\n\n### Action items\n\n'
                '- [ ] Sam: draft the plan for ATL-12 (carried from 2026-12-14)\n\n## Week of 2026-12-14\n\n### Action items\n\n'
                '- [x] ~~Sam: draft the plan for ATL\\-12~~\n- [x] Alex: approve leave\n')
    code, out, err = run('uncarry', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec), '--checked', str(exp),
                         '--out', str(Path(tmp) / 'u.md'), *v)
    secs = out['sections'] if code == 0 else []
    check('uncarry removes only lines ticked at their source', len(secs) == 1 and len(secs[0]['remove']) == 1
          and secs[0]['content'] == [], (out, err))
    code, out, _ = run('uncarry', '--series', '1on1-sam', '--date', '2026-12-21', '--dump', str(rec), *v)
    check('uncarry without the export removes nothing', code == 0 and out['sections'] == [], out)
    exp2 = write(Path(tmp) / 'export2.md', '## Week of 2026-12-21\n\n- [x] Sam: draft the plan for [ATL-12](https://x) (carried from 2026-12-14)\n')
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-28', '--dump', str(rec), '--checked', str(exp2), *v)
    check('--checked keeps a ticked item from carrying', code == 0 and 'Action items' not in out['carried'], out)
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-28', '--dump', str(rec), *v)
    check('without the export the item carries', code == 0 and len(out['carried'].get('Action items', [])) == 1, out)

    # a 1.0 record: one-line goals and "Their topics" / "My topics" headings
    old = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Old.md',
                '# 2026\n\n## Goal tracker\n\n## Week of 2026-11-30\n\n### Their topics\n\n- Vacation plans\n\n### My topics\n\n'
                '- Hiring\n\n### Goals\n\n- G01 Lead the migration (status: on-track; target: 2027-03-31)\n- G02 Mentor Bo (status: done)\n\n'
                '### Action items\n\n- Sam: book travel\n\n### Notes\n\n')
    code, out, _ = run('occurrence', '--series', '1on1-sam', '--date', '2026-12-07', '--dump', str(old), *v)
    check('1.0 one-line goals carry as blocks', code == 0 and out['carried']['Goals'][:2] == [
        'Goal G01: Lead the migration', 'Set: 2026-11-30 \u00b7 Target: 2027-03-31 \u00b7 Status: On track'], out)
    code, out, _ = run('carry', '--series', '1on1-sam', '--date', '2026-11-30', '--dump', str(old), *v)
    check('1.0 topic headings still read', code == 0 and [t['text'] for t in out['topics']] == ['Vacation plans', 'Hiring'], out)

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
    check('map check refuses a changed layout', code == 1 and isinstance(out, dict) and out.get('status') == 'changed', out)


def other_tests(vault, tmp, v):
    items = [{'key': 'A-1', 'title': 'Login bug', 'status': 'In Progress', 'status-category': 'in-progress', 'priority': 'High', 'days-in-status': 7},
             {'key': 'A-2', 'title': 'Old idea', 'status': 'Backlog', 'status-category': 'todo', 'priority': 'On hold', 'days-in-status': 40},
             {'key': 'A-3', 'title': 'Crash', 'status': 'In Progress', 'status-category': 'in-progress', 'priority': 'Blocker',
              'days-in-status': 1, 'blocked': True},
             {'key': 'A-4', 'title': 'Shipped', 'status': 'Done', 'status-category': 'done', 'priority': 'Medium', 'resolved': '2026-12-16'},
             {'key': 'A-5', 'title': 'Ancient', 'status': 'Done', 'status-category': 'done', 'priority': 'Low', 'resolved': '2026-11-01'}]
    items += [{'key': 'A-6', 'title': 'Review | merge', 'status': 'Waiting for review', 'status-category': 'in-progress',
               'priority': 'P1 Major', 'days-in-status': 2, 'url': 'https://tracker.example/browse/A-6'},
              {'key': 'A-7', 'title': 'Odd', 'status': 'To Do', 'status-category': 'todo', 'priority': 'Someday'},
              {'key': 'A-8', 'title': 'Newer', 'status': 'To Do', 'status-category': 'todo', 'priority': 'P2', 'days-in-status': 3},
              {'key': 'A-9', 'title': 'Older', 'status': 'To Do', 'status-category': 'todo', 'priority': 'High', 'days-in-status': 9}]
    code, out, _ = run('work-review', '--series', '1on1-sam', '--items', jfile(tmp, 'wr.json', items), '--since', '2026-12-14',
                       '--scope', "Sam's open items", *v)
    check('work review table', code == 0 and out['content'][0].startswith('Refreshed from the tracker ')
          and "\u00b7 Sam's open items \u00b7 overwritten on each prep" in out['content'][0] and out['content'][1:] == [
        '| Item | Summary | Status | Days in status | Flags |',
        '| A-3 (p0) | Crash | In Progress | 1 | blocked |',
        '| [A-6](https://tracker.example/browse/A-6) (p1) | Review / merge | Waiting for review | 2 | blocked |',
        '| A-1 (p2) | Login bug | In Progress | 7 | stale |',
        '| A-9 (p2) | Older | To Do | 9 | stale |', '| A-8 (p2) | Newer | To Do | 3 |  |',
        '| A-2 (p6) | Old idea | Backlog | 40 |  |', '| A-7 (someday) | Odd | To Do |  |  |',
        '| A-4 (p3) | Shipped | Done |  | done since last time |']
          and out['flags'] == {'blocked': 2, 'stale': 2, 'done-since': 1}, out)
    lf = write(Path(tmp) / 'l.md', 'Ask about ATL-7 and ABC-9, see [ATL-8](https://x) and UTF-8\n')
    code, out, _ = run('links', '--series', '1on1-sam', '--file', str(lf), *v)
    check('key links only for link-projects', code == 0 and out['content'] == [
        'Ask about [ATL-7](https://tracker.example/browse/ATL-7) and ABC-9, see [ATL-8](https://x) and UTF-8'], out)
    drafts = [{'person': 'Sam Lee', 'base': 'Thanks for today: notes are in the doc.', 'lines': [
        {'text': 'Draft the plan by Friday', 'source': 'their-action'}, {'text': 'Send the rubric link', 'source': 'asked'},
        {'text': 'I will review the budget', 'source': 'user-commitment'},
        {'text': 'a', 'source': 'their-action'}, {'text': 'b', 'source': 'their-action'}, {'text': 'c', 'source': 'their-action'}]},
              {'person': 'Bo Chan', 'base': 'Thanks!', 'lines': [{'text': 'Share the deck', 'source': 'asked'}]}]
    code, out, _ = run('messages', '--series', '1on1-sam', '--file', jfile(tmp, 'm.json', drafts), *v)
    d0 = out['drafts'][0] if code == 0 else {}
    check('reminders capped and numbered, required first', code == 0 and [(x['n'], x['text']) for x in d0['lines']] ==
          [(1, 'Send the rubric link'), (2, 'Draft the plan by Friday'), (3, 'a'), (4, 'b')] and d0['left-out'] == ['c']
          and out['drafts'][1]['lines'][0]['n'] == 5 and len(out['refused']) == 1, out)
    code, out, _ = run('messages', '--series', '1on1-sam', '--file', jfile(tmp, 'm.json', drafts), '--send', '1, 5', *v)
    check('send picks lines', code == 0 and out['send'][0]['text'] == 'Thanks for today: notes are in the doc.\n- Send the rubric link'
          and out['send'][1]['text'] == 'Thanks!\n- Share the deck', out)

    b = write(Path(tmp) / 'b.md', 'Notes for the meeting.\n')
    code, out, _ = run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b), *v)
    code, out, _ = run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b), *v)
    p = vault / 'Work' / 'Briefings' / '2026-12-21' / '1on1-sam 2026-12-21.md'
    bt = p.read_text(encoding='utf-8')
    check('briefing saved and refreshed', code == 0 and out['refreshed'] == 1 and 'visibility: private' in bt
          and 'tags: [type/briefing, status/active]' in bt and re.search(r'^updated: \d{4}-\d\d-\d\d$', bt, re.M), out)
    b2 = write(Path(tmp) / 'b2.md', '# Briefing: my own title\n\nNotes.\n')
    run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b2), *v)
    check('briefing keeps one title', p.read_text(encoding='utf-8').count('\n# ') == 1, p.read_text(encoding='utf-8'))
    ch = write(Path(tmp) / 'ch.md', 'Tracker: F0003 added\n- Note written for Sam\n')
    code, out, _ = run('briefing', 'save', '--series', '1on1-sam', '--date', '2026-12-21', '--file', str(b), '--changed', str(ch), *v)
    bt = p.read_text(encoding='utf-8')
    check('briefing changed list first', code == 0 and out['refreshed'] == 3 and '## Changed since you last saw this\n\n- Tracker: F0003 added\n'
          '- Note written for Sam' in bt and bt.index('Changed since') < bt.index('Notes for the meeting'), bt)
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
          and out['page'] == 'Work/Cadence/atlas/atlas Project.md', out)

    review_tests(vault, tmp, v)
    run('review', 'add', '--file', jfile(tmp, 'rvm.json', [{'kind': 'record-update', 'series': 'demo', 'citation': 'Demo day 2026-12-17',
        'date': '2026-12-17', 'change': {'text': 'First line\nSecond line'}, 'why': 'Said in the demo'}]), *v)
    md = (vault / 'Work' / 'Cadence' / 'Wrap Review.md').read_text(encoding='utf-8')
    check('a proposal over several lines stays one list item', 'First line\n   Second line' in md, md)
    code, out, _ = run('guide')
    check('guide', code == 0 and out['version'] == 2 and any('not by typing [x]' in x for x in out['content'])
          and any('never adds, rewords or removes' in x for x in out['content']), out)
    code, out, _ = run('check', *v)
    check('check passes', code == 0 and out['problems'] == [], out)
    check('check notes an empty schedule timezone', any('no timezone' in n for n in out.get('notes') or []), out)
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
    check('the review page has the kernel\'s frontmatter', re.match(r'---\ntype: wrap-review\ncreated: \S+\nupdated: \S+\ntags: \[type/wrap-review, status/active\]\naliases: \[\]\nvisibility: private\n---', md), md)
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


def record_fix_tests(vault, tmp, v):
    code, out, err = run('occurrence', '--series', 'demo', '--date', '2026-12-17', '--dump', 'Work/Cadence/demo/demo Record.md', '--dry-run', *v)
    rec = vault / 'Work' / 'Cadence' / 'demo' / 'demo Record.md'
    check('a dry run writes nothing', code == 0 and out.get('would-create-record') == 'Work/Cadence/demo/demo Record.md'
          and out['dry-run'] is True and not rec.exists(), (out, err))
    code, out, err = run('occurrence', '--series', 'demo', '--date', '2026-12-17', '--dump', 'Work/Cadence/demo/demo Record.md', *v)
    check('occurrence creates a missing local record', code == 0 and out.get('created-record') == 'Work/Cadence/demo/demo Record.md'
          and rec.exists() and 'type: meeting-record' in rec.read_text(encoding='utf-8')
          and rec.read_text(encoding='utf-8').startswith('---\ntype: meeting-record\ncreated: ')
          and '\n# ' not in rec.read_text(encoding='utf-8'), (out, err))
    check('a custom ceremony uses its format as the agenda', out.get('template') == 'custom'
          and out['outline'][2:] == ['## Demos', '', '## Questions', '', '## Action items', ''], out)
    code, out, err = run('occurrence', '--series', 'sync', '--date', '2026-12-17', '--dump', 'Work/Cadence/sync/sync Record.md', *v)
    check('a series with record none has nothing to prepare', code == 1 and 'keeps no record' in out['error'], (out, err))
    code, out, err = run('occurrence', '--series', 'demo', '--date', '2026-12-17', '--dump', 'Work/Other.md', *v)
    check('a missing page that isn\'t the record is an error, not a traceback', code == 1 and 'isn\'t this series' in out['error']
          and 'Traceback' not in err, (out, err))
    code, out, err = run('carry', '--series', 'leads', '--date', '2026-12-17', '--dump', 'none.md', *v)
    check('carry on a series without topic sections is empty, not an error', code == 0 and out['topics'] == [], (out, err))
    code, out, _ = run('check', *v)
    check('check notes a local record not created yet', any(n.startswith('atlas: no local record yet') for n in out['notes']), out)
    code, out, err = run('occurrence', '--series', 'atlas', '--date', '2026-12-17', '--dry-run', *v)
    check('a dry run without --dump finds the local record and the project page', code == 0
          and out.get('would-create-record') == 'Work/Cadence/atlas/atlas Record.md'
          and out.get('would-create-project-page') == 'Work/Cadence/atlas/atlas Project.md'
          and not (vault / 'Work' / 'Cadence' / 'atlas').exists(), (out, err))
    code, out, err = run('occurrence', '--series', 'atlas', '--date', '2026-12-17', *v)
    pp = vault / 'Work' / 'Cadence' / 'atlas' / 'atlas Project.md'
    check('the first prep of a project series creates its project page', code == 0 and out.get('created-project-page') == 'Work/Cadence/atlas/atlas Project.md'
          and pp.is_file() and 'type: project-context' in pp.read_text(encoding='utf-8') and '## Decisions' in pp.read_text(encoding='utf-8'), (out, err))
    cfgp = vault / '_2b' / 'config' / 'meeting-cadence.json'
    keep = cfgp.read_text(encoding='utf-8')
    cc = json.loads(keep)
    cc['series']['demo']['record'] = {'platform': 'local', 'their-doc': 'https://docs.example/their'}
    cfgp.write_text(json.dumps(cc), encoding='utf-8')
    b = write(Path(tmp) / 'bd.md', 'Notes.\n')
    code, out, err = run('briefing', 'save', '--series', 'demo', '--date', '2026-12-17', '--file', str(b), *v)
    bt = (vault / out.get('path', 'x')).read_text(encoding='utf-8') if code == 0 else ''
    check('the briefing shows a link-only document', '](https://docs.example/their)' in bt and bt.startswith('---\ntype: briefing\n'), (out, err, bt))
    cfgp.write_text(keep, encoding='utf-8')
    ar = vault / 'Work' / 'Cadence' / 'atlas' / 'atlas Record.md'
    write(ar, '---\ntype: meeting-record\n---\n\n# Week of 2026-12-21\n\n## Goals and milestones\n\nShip v1 by March\n- Milestone: beta\n\n'
              '## Action items\n\n- [ ] Sam: write the plan\n- [x] Done one\n\n## Risks and blockers\n\n- Vendor late\n')
    code, out, err = run('occurrence', '--series', 'atlas', '--date', '2026-12-28', '--dump', str(ar), *v)
    c = out.get('carried') or {} if code == 0 else {}
    check('a project carries goal lines as written and keeps open items\' checkboxes',
          c.get('Goals and milestones') == ['Ship v1 by March', '- Milestone: beta']
          and c.get('Action items') == ['- [ ] Sam: write the plan (carried from 2026-12-21)']
          and c.get('Risks and blockers') == ['- Vendor late (carried from 2026-12-21)'], (out, err))
    gb = '### Goals\n\nGoal G1: Ship\nSet: 2026-12-01 \u00b7 Target: TBD \u00b7 Status: On track\nSuccess criteria:\n- [ ] Tests pass\n\nProgress this week:\n'
    yr = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Years.md',
               '# 2027\n\n## Goal tracker\n\n## Week of 2027-01-04\n\n' + gb + '\n'
               '# 2026\n\n## Goal tracker\n\n## Week of 2026-12-28\n\n' + gb + '- moved forward\n')
    cc = json.loads(keep)
    cc['series']['boss']['record'] = {'platform': 'local', 'their-doc': 'https://docs.example/theirs'}
    cfgp.write_text(json.dumps(cc), encoding='utf-8')
    code, out, err = run('occurrence', '--series', 'boss', '--date', '2027-01-06', *v)
    check('a 1:1 the other person leads gets no Goal tracker', code == 0 and out['step'] == 'year' and '## Goal tracker' not in out['outline'], (out, err))
    ob = vault / 'Work' / 'Cadence' / 'boss' / 'boss Record.md'
    code, out, err = run('goals', '--series', 'boss', '--dump', str(ob), *v)
    check('goals on such a record is done with a note', code == 0 and out.get('done') is True and out['content'] == [], (out, err))
    cfgp.write_text(keep, encoding='utf-8')
    ph = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Ph.md', '# 2027\n\n## Goal tracker\n\n## Week of 2027-01-04\n\n### Goals\n\n'
               'Goal G1: (set a new goal together)\nSet: 2027-01-04 \u00b7 Target: TBD \u00b7 Status: Not started\nSuccess criteria:\n\nProgress this week:\n')
    code, out, err = run('goal-apply', '--series', '1on1-sam', '--date', '2027-01-04', '--dump', str(ph),
                         '--file', jfile(tmp, 'gph.json', {'goal': 'G1', 'text': 'Ship the beta'}), *v)
    check('goal-apply sets the placeholder goal by its ID', code == 0 and out['content'][0] == 'Goal G1: Ship the beta', (out, err))
    code, out, err = run('carry', '--series', '1on1-sam', '--date', '2027-01-06', '--dump', str(yr), *v)
    check('carry takes the meeting\'s own date in a weekly occurrence', code == 0 and out.get('occurrence') == '2027 > Week of 2027-01-04', (out, err))
    write(ar, '---\ntype: meeting-record\n---\n\n# Week of 2026-12-21\n\n## Risks and blockers\n\n- None (from Alex)\n- N/A\n- Vendor late\n')
    code, out, err = run('occurrence', '--series', 'atlas', '--date', '2026-12-28', '--dump', str(ar), *v)
    check('a line that only says "None" isn\'t carried', code == 0 and out['carried'].get('Risks and blockers') == ['- Vendor late (carried from 2026-12-21)'], (out, err))
    b = write(Path(tmp) / 'bn.md', 'Notes.\n')
    code, out, err = run('briefing', 'save', '--series', 'demo', '--date', '2027-02-01', '--file', str(b), '--now', '2027-02-01', *v)
    bt = (vault / out.get('path', 'x')).read_text(encoding='utf-8') if code == 0 else ''
    check('--now sets the created and updated dates', 'created: 2027-02-01\nupdated: 2027-02-01\n' in bt, (out, err, bt))
    code, out, err = run('goals', '--series', '1on1-sam', '--dump', str(yr), '--year', '2027', *v)
    g1 = next((g for g in out.get('goals') or [] if g['id'] == 'G1'), {}) if code == 0 else {}
    check('a goal only carried into the new year keeps the date it was last discussed', g1.get('last') == '2026-12-28', (out, err))


def focus_tests(vault, tmp, v):
    write(vault / '_2b' / 'config' / 'professional-base.json', json.dumps({'config-version': 1, 'roles': [
        {'id': 'qa-engineer', 'name': 'QA engineer', 'shared-url': 'https://docs.example/qa'}]}))
    write(vault / 'Work' / 'Roles' / 'QA engineer.md', '---\ntype: role\nrole: qa-engineer\nvisibility: org\n---\n\n# QA engineer\n\n'
          '## Core responsibilities\n\n### Daily\n\n- C1 Test items as they reach testing Done when: nothing waits past a day\n\n'
          '### Per event\n\n- C2 Write a test plan for each release\n\n## Change log\n\n- 2026-12-01 \u00b7 effective 2026-12-01 \u00b7 role page created \u00b7 why: role set up\n')
    write(vault / 'Contacts' / 'Sam Lee.md', '---\nids: [email:sam@example.com]\nmanager: "[[Alex Rivera]]"\nroles: [qa-engineer]\n---\n# Sam\n')
    rec = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Focus.md', '# 2026\n\n## Goal tracker\n\nNo goals yet.\n\n## Week of 2026-12-14\n\n### Notes\n\n')
    code, out, err = run('focus', '--series', '1on1-sam', '--dump', str(rec), '--out', str(Path(tmp) / 'f.md'), *v)
    check('focus: a missing section comes back to insert after the goal tracker', code == 0 and out['step'] == 'insert'
          and out['place'] == {'mode': 'after', 'path': '2026 > Goal tracker'} and out['allowed'] == ['2026']
          and out['outline'][:5] == ['# Focus responsibilities', '', 'Roles: [[QA engineer]]', '', 'No focus responsibilities yet.'], (out, err))
    run('insert', str(rec), '--outline', str(Path(tmp) / 'f.md'), '--after', '2026 > Goal tracker', '--allowed', '2026', *v, script=SHARED)
    changes = {'changes': [
        {'action': 'add', 'role': 'qa-engineer', 'item': 'C2', 'why': 'releases slipped on missing plans'},
        {'action': 'add', 'text': 'Run the weekly bug triage', 'often': 'Weekly', 'why': 'taking it over from the lead'},
        {'action': 'add', 'role': 'qa-engineer', 'item': 'C9', 'why': 'x'},
        {'action': 'drop', 'id': 'F7', 'why': 'x'},
        {'action': 'add', 'text': 'No reason'}]}
    code, out, err = run('focus', '--series', '1on1-sam', '--dump', str(rec), '--file', jfile(tmp, 'fc.json', changes),
                         '--date', '2026-12-14', '--out', str(Path(tmp) / 'fc.md'), *v)
    check('focus: changes applied, refused ones listed', code == 0 and out['step'] == 'write' and out['section'] == '2026 > Focus responsibilities'
          and out['content'] == [
              'Roles: [[QA engineer]]', '', '| Responsibility | From | How often | Since |', '|---|---|---|---|',
              '| F1 Write a test plan for each release | QA engineer C2 | Per event | 2026-12-14 |',
              '| F2 Run the weekly bug triage | Own | Weekly | 2026-12-14 |', '', 'Changes:',
              '- 2026-12-14 (Week of 2026-12-14): added F1 "Write a test plan for each release" \u00b7 why: releases slipped on missing plans',
              '- 2026-12-14 (Week of 2026-12-14): added F2 "Run the weekly bug triage" \u00b7 why: taking it over from the lead']
          and sorted(r['reason'][:8] for r in out['refused']) == ['every ch', 'no focus', 'no item '], (out, err))
    code, out, err = run('next', str(rec), '--section', '2026 > Focus responsibilities', '--content', str(Path(tmp) / 'fc.md'),
                         '--allowed', '2026', *v, script=SHARED)
    code, out, err = run('focus', '--series', '1on1-sam', '--dump', str(rec), *v)
    check('focus: read back from the record', code == 0 and [i['id'] for i in out['items']] == ['F1', 'F2'] and len(out['changes']) == 2
          and out['items'][0]['from'] == 'QA engineer C2', (out, err, rec.read_text(encoding='utf-8')))
    changes = {'changes': [{'action': 'change', 'id': 'F2', 'often': 'Twice a week', 'why': 'more bugs coming in'},
                           {'action': 'drop', 'id': 'F1', 'why': 'plans are routine now'}]}
    code, out, err = run('focus', '--series', '1on1-sam', '--dump', str(rec), '--file', jfile(tmp, 'fc2.json', changes),
                         '--date', '2026-12-21', '--out', str(Path(tmp) / 'fc2.md'), *v)
    check('focus: change and drop', code == 0 and out['content'][4] == '| F2 Run the weekly bug triage | Own | Twice a week | 2026-12-14 |'
          and out['content'][-2:] == [
              '- 2026-12-21 (Week of 2026-12-21): changed F2 often "Weekly" \u2192 "Twice a week" \u00b7 why: more bugs coming in',
              '- 2026-12-21 (Week of 2026-12-21): dropped F1 "Write a test plan for each release" \u00b7 why: plans are routine now'], (out, err))
    run('next', str(rec), '--section', '2026 > Focus responsibilities', '--content', str(Path(tmp) / 'fc2.md'), '--allowed', '2026', *v, script=SHARED)
    code, out, err = run('occurrence', '--series', '1on1-sam', '--date', '2027-01-04', '--dump', str(rec), *v)
    check('focus: the new year carries the list without its changes', code == 0 and out['step'] == 'year' and out['outline'] == [
        '# 2027', '', '## Goal tracker', '', '## Focus responsibilities', '', 'Roles: [[QA engineer]]', '',
        '| Responsibility | From | How often | Since |', '|---|---|---|---|', '| F2 Run the weekly bug triage | Own | Twice a week | 2026-12-14 |', ''], (out, err))
    code, out, err = run('occurrence', '--series', '1on1-sam', '--date', '2028-01-03', '--dump', str(rec), '--dry-run', *v)
    check('a dry run at the year step previews the occurrence', code == 0 and out['step'] == 'year'
          and (out.get('occurrence-preview') or [''])[0] == '# Week of 2028-01-03', (out, err))
    code, out, err = run('run', 'record', '--series', 'demo', '--kind', 'wrap', '--occurrence', 'Week of 2026-12-14', *v)
    check('run record takes an occurrence name', code == 0 and out['recorded']['occurrence'] == '2026-12-14', (out, err))
    code, out, err = run('focus', '--series', 'boss', '--dump', str(rec), *v)
    check('focus: never in a record the user doesn\'t lead', code == 1 and '--page' in out['error'], out)
    code, out, err = run('focus', '--page', 'Alex Rivera', '--file', jfile(tmp, 'fc3.json', {'changes': [
        {'action': 'add', 'text': 'Weekly status note to my manager', 'often': 'Weekly', 'why': 'agreed with my manager'}]}),
        '--date', '2026-12-18', '--out', str(Path(tmp) / 'fp.md'), *v)
    check('focus: the user\'s own list on their contact page', code == 0 and out['step'] == 'insert'
          and out['place'] == {'mode': 'into', 'path': 'Alex'} and out['allowed'] == ['Focus responsibilities']
          and out['outline'][4] == '| Responsibility | From | How often | Since |'
          and out['outline'][9] == '- 2026-12-18: added F1 "Weekly status note to my manager" \u00b7 why: agreed with my manager', (out, err))
    code, out, _ = run('review', 'add', '--file', jfile(tmp, 'rv.json', [{'kind': 'focus-update', 'series': '1on1-sam',
                                                                         'change': {'text': 'Focus on test plans', 'changes': [{'action': 'add'}]},
                                                                         'why': 'from the 1:1'}]), *v)
    check('focus-update proposals need each change\'s why', code == 1 and 'focus-update' in out['error'], out)
    cfgp = vault / '_2b' / 'config' / 'meeting-cadence.json'
    cc = json.loads(cfgp.read_text(encoding='utf-8'))
    cc['series']['1on1-sam']['focus'] = True
    cfgp.write_text(json.dumps(cc), encoding='utf-8')
    fresh = write(vault / 'Work' / 'Cadence' / '1on1-sam' / 'Fresh.md', '---\ntype: meeting-record\n---\n')
    code, out, err = run('occurrence', '--series', '1on1-sam', '--date', '2027-02-01', '--dump', str(fresh), *v)
    check('focus: true puts the section in a new year', code == 0 and out['step'] == 'year' and out['outline'][4:9] == [
        '## Focus responsibilities', '', 'Roles: [[QA engineer]]', '', 'No focus responsibilities yet.'], (out, err))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'v'
        setup(vault)
        v = ['--vault', str(vault)]
        plan_tests(vault, tmp, v)
        record_tests(vault, tmp, v)
        map_tests(vault, tmp, v)
        other_tests(vault, tmp, v)
        record_fix_tests(vault, tmp, v)
        focus_tests(vault, tmp, v)
    if failures:
        print(f'{len(failures)} failure(s):')
        for f in failures:
            print('  ' + f)
        sys.exit(1)
    print('meeting-cadence self-test: all checks passed')


if __name__ == '__main__':
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print(__doc__)
        sys.exit(0)
    main()
