"""Self-test for modules/professional-base/scripts: builds a temporary vault and runs each script as an agent would.

Usage: python -E -P modules/professional-base/scripts/self_test.py      (exit code 0 when every check passes)
The build runs it on every release; it writes only inside a temporary folder it removes afterwards.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
failures = []


def check(name, cond, detail=''):
    if not cond:
        failures.append(f'{name}: {detail}')


def run(script, *args):
    r = subprocess.run([sys.executable, '-E', '-P', '-B', str(HERE / script), *args],
                       capture_output=True, text=True, encoding='utf-8')
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        out = r.stdout
    return r.returncode, out, r.stderr


def page(fields, body='\n# Person\n\nNotes stay.\n'):
    return '---\ntype: contact\n' + ''.join(f'{k}: {v}\n' for k, v in fields.items()) + '---\n' + body


def fm_of(path):
    sys.path.insert(0, str(HERE))
    import people
    return people.frontmatter(Path(path).read_text(encoding='utf-8'))


def tz_ok(name):
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(name)
        return True
    except Exception:
        return False


def people_tests(vault, v):
    c = vault / 'Contacts'
    code, out, err = run('people.py', 'index', *v)
    names = {p['page']: p for p in out['people']}
    check('index skips the template', code == 0 and set(names) == {'Sam Lee', 'Ana Diaz', 'Bo Park'}, out)
    check('index reads a quoted link', names['Sam Lee'].get('manager') == 'Ana Diaz', names.get('Sam Lee'))

    code, out, _ = run('people.py', 'resolve', 'SAM@example.com', *v)
    check('resolve email', code == 0 and {m['page'] for m in out['matches']} == {'Sam Lee', 'Bo Park'}
          and out['internal'] is True, out)
    code, out, _ = run('people.py', 'resolve', 'chat:bo', *v)
    check('resolve unverified', out['matches'] and out['matches'][0]['verified'] is False and 'internal' not in out, out)
    code, out, _ = run('people.py', 'resolve', 'x@other.org', *v)
    check('resolve external', out['matches'] == [] and out['internal'] is False, out)

    code, out, _ = run('people.py', 'check', *v)
    kinds = sorted(p['kind'] for p in out['problems'])
    check('check finds problems', code == 1 and kinds == ['duplicate-id', 'missing-page', 'one-sided', 'status', 'unknown-role'], out)
    check('check lists unverified', out['unverified'] == [{'page': 'Bo Park', 'id': 'chat:bo'}], out)

    code, out, _ = run('people.py', 'link', 'Sam Lee', 'manager', 'Ana Diaz', '--dry-run', *v)
    check('link dry run writes nothing', code == 0 and 'reports' not in (fm_of(c / 'Ana Diaz.md') or {}), out)
    code, out, _ = run('people.py', 'link', 'Sam Lee', 'manager', 'Ana Diaz', *v)
    ana = fm_of(c / 'Ana Diaz.md')
    check('link writes the other side', code == 0 and ana['reports'] == ['[[Sam Lee]]'], ana)
    raw = (c / 'Ana Diaz.md').read_bytes()
    check('link keeps the body', raw.endswith(b'Notes stay.\r\n'), raw)
    check('link keeps CRLF', b'\n' not in raw.replace(b'\r\n', b''), raw)
    code, out, _ = run('people.py', 'check', *v)
    check('one-sided fixed', not any(p['kind'] == 'one-sided' for p in out['problems']), out)

    code, out, _ = run('people.py', 'link', 'Sam Lee', 'manager', 'Bo Park', *v)
    sam, ana, bo = fm_of(c / 'Sam Lee.md'), fm_of(c / 'Ana Diaz.md'), fm_of(c / 'Bo Park.md')
    check('new manager moves the old one', sam['manager'] == '[[Bo Park]]' and sam['previous-managers'] == ['[[Ana Diaz]]']
          and ana['reports'] == [] and ana['previous-reports'] == ['[[Sam Lee]]'] and bo['reports'] == ['[[Sam Lee]]'], (sam, ana, bo))
    code, out, _ = run('people.py', 'link', 'Bo Park', 'reports', 'Sam Lee', '--remove', *v)
    sam, bo = fm_of(c / 'Sam Lee.md'), fm_of(c / 'Bo Park.md')
    check('remove moves to previous', code == 0 and sam['manager'] is None and '[[Bo Park]]' in sam['previous-managers']
          and bo['reports'] == [] and bo['previous-reports'] == ['[[Sam Lee]]'], (sam, bo))
    code, out, _ = run('people.py', 'link', 'Sam Lee', 'teams', 'Ghost Team', *v)
    check('one-way field to a non-person', code == 0 and 'note' in out, out)
    code, out, _ = run('people.py', 'link', 'Sam Lee', 'manager', 'Nobody', *v)
    check('link refuses a missing person', code == 1, out)

    code, out, _ = run('people.py', 'touch', 'Sam Lee', '1on1', '--date', '2026-12-21', *v)
    check('touch writes last-type', code == 0 and fm_of(c / 'Sam Lee.md')['last-1on1'] == '2026-12-21', out)
    code, out, _ = run('people.py', 'touch', 'Sam Lee', 'Bad Type', *v)
    check('touch refuses a bad type', code == 1, out)


def workhours_tests(vault, v):
    code, out, _ = run('workhours.py', 'effective', 'Sam Lee', *v)
    check('person hours win', code == 0 and out['working-hours'] == 'mon-thu 08:00-16:00' and out['working-hours-from'] == 'person', out)
    code, out, _ = run('workhours.py', 'effective', 'Ana Diaz', *v)
    check('role hours next', out['working-hours'] == 'mon-fri 07:00-15:00' and out['working-hours-from'] == 'role qa-engineer'
          and out['timezone-from'] == 'organization', out)
    code, out, _ = run('workhours.py', 'effective', 'Bo Park', *v)
    check('organization hours last', out['working-hours'] == 'mon-fri 09:00-17:00' and out['working-hours-from'] == 'organization', out)
    if not (tz_ok('America/New_York') and tz_ok('America/Los_Angeles')):
        print('note: no timezone database here; timezone checks skipped')
        return
    code, out, _ = run('workhours.py', 'elapsed', 'Ana Diaz', '2026-12-17T14:00', '2026-12-18T08:00', *v)
    check('elapsed skips nights', code == 0 and out['minutes'] == 120, out)
    code, out, _ = run('workhours.py', 'elapsed', 'Ana Diaz', '2026-12-18T14:00', '2026-12-22T08:00', *v)
    check('elapsed skips weekends and holidays', out['minutes'] == 120, out)
    code, out, _ = run('workhours.py', 'elapsed', 'Sam Lee', '2026-12-28T00:00', '2027-01-05T00:00', *v)
    check('elapsed skips time off', out['minutes'] == 960, out)
    code, out, _ = run('workhours.py', 'show', 'Sam Lee', '2026-12-21T13:00', *v)
    check('show both times', code == 0 and out['text'] == '13:00 EST (10:00 for them)', out)
    code, out, _ = run('workhours.py', 'show', 'Bo Park', '2026-12-21T13:00', *v)
    check('show one time when the same', out['text'] == '13:00 EST', out)


def para(start, text, style='NORMAL_TEXT', bullet=False):
    end = start + len(text.encode('utf-16-le')) // 2 + 1
    p = {'elements': [{'textRun': {'content': text + '\n'}}], 'paragraphStyle': {'namedStyleType': style}}
    if bullet:
        p['bullet'] = {'listId': 'l1'}
    return {'startIndex': start, 'endIndex': end, 'paragraph': p}, end


def gdoc(spec, rev='r1'):
    content, pos = [], 1
    for text, style, bullet in spec:
        e, pos = para(pos, text, style, bullet)
        content.append(e)
    return {'documentId': 'd1', 'revisionId': rev, 'body': {'content': content}}


def shared_doc_tests(tmp, vault):
    t = Path(tmp)
    two = t / 'two.md'
    two.write_text('- one\n- two\n', encoding='utf-8')
    doc = gdoc([('Agenda', 'HEADING_1', False), ('old item', 'NORMAL_TEXT', True), ('Notes', 'HEADING_1', False), ('keep', 'NORMAL_TEXT', False)])
    g = t / 'g.json'
    g.write_text(json.dumps(doc), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'sections', str(g))
    check('gdoc sections', code == 0 and [s['path'] for s in out['sections']] == ['Agenda', 'Notes']
          and out['sections'][0]['text'] == ['- old item'], out)
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda')
    reqs = out['call']['requests'] if isinstance(out, dict) and 'call' in out else []
    check('gdoc call', code == 0 and out['done'] is False and out['call']['writeControl'] == {'requiredRevisionId': 'r1'}, out)
    check('gdoc delete and insert', reqs[:2] == [{'deleteContentRange': {'range': {'startIndex': 8, 'endIndex': 17}}},
                                                 {'insertText': {'location': {'index': 8}, 'text': 'one\ntwo\n'}}], reqs)
    check('gdoc bullets', reqs[-1] == {'createParagraphBullets': {'range': {'startIndex': 8, 'endIndex': 15},
                                                                  'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'}}, reqs)
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(two), '--allowed', 'Notes')
    check('gdoc refuses a section not owned', code == 1, out)
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(two))
    check('gdoc refuses without --allowed', code == 1, out)
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Notes', '--content', str(two), '--allowed', 'Notes')
    reqs = out['call']['requests']
    check('gdoc last section keeps the final newline', reqs[0] == {'deleteContentRange': {'range': {'startIndex': 23, 'endIndex': 27}}}
          and reqs[1]['insertText']['text'] == 'one\ntwo', reqs)
    done = gdoc([('Agenda', 'HEADING_1', False), ('one', 'NORMAL_TEXT', True), ('two', 'NORMAL_TEXT', True), ('Notes', 'HEADING_1', False)])
    g.write_text(json.dumps(done), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda')
    check('gdoc done', code == 0 and out == {'done': True, 'section': 'Agenda'}, out)
    emoji = t / 'emoji.md'
    emoji.write_text('\U0001F600 ok\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(emoji), '--allowed', 'Agenda')
    style = [r for r in out['call']['requests'] if 'updateParagraphStyle' in r][0]['updateParagraphStyle']['range']
    check('gdoc counts UTF-16 units', style == {'startIndex': 8, 'endIndex': 14}, style)
    head = t / 'head.md'
    head.write_text('## New\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(head), '--allowed', 'Agenda')
    check('content headings refused', code == 1, out)
    guide = t / 'guide.md'
    guide.write_text('Add your topics under Their topics.\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'guide', str(g), '--version', '1', '--content', str(guide))
    reqs = out['call']['requests']
    check('gdoc guide missing', out['status'] == 'missing' and reqs[0]['insertText']['location'] == {'index': 21}
          and reqs[1]['updateParagraphStyle']['paragraphStyle'] == {'namedStyleType': 'HEADING_1'}, out)
    tabs = {'documentId': 'd2', 'revisionId': 'r9', 'tabs': [
        {'tabProperties': {'tabId': 't.1', 'title': 'Sam'}, 'documentTab': {'body': doc['body']}},
        {'tabProperties': {'tabId': 't.2', 'title': 'Ana'}, 'documentTab': {'body': doc['body']}}]}
    g.write_text(json.dumps(tabs), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Ana > Agenda', '--content', str(two), '--allowed', 'Ana')
    check('gdoc tabs', code == 0 and out['call']['requests'][1]['insertText']['location'] == {'index': 8, 'tabId': 't.2'}, out)
    code, out, _ = run('shared_doc.py', 'next', str(g), '--section', 'Agenda', '--content', str(two), '--allowed', 'Ana')
    check('gdoc ambiguous heading refused', code == 1, out)
    g.write_text(json.dumps({'documentId': 'd3', 'body': {'content': []}}), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'sections', str(g))
    check('gdoc without revision refused', code == 1, out)

    cf = t / 'c.json'
    cf.write_text(json.dumps({'id': '42', 'title': 'Sam / Ana', 'version': {'number': 3},
                              'body': {'storage': {'value': '<h2>Agenda</h2><p>old</p><h2>Notes</h2><p>x &amp; y</p>'}}}), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'next', str(cf), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda')
    check('confluence call', code == 0 and out['call']['version'] == 4
          and out['call']['body'] == '<h2>Agenda</h2><ul><li>one</li><li>two</li></ul><h2>Notes</h2><p>x &amp; y</p>', out)
    code, out, _ = run('shared_doc.py', 'sections', str(cf))
    check('confluence text unescaped', out['sections'][1]['text'] == ['x & y'], out)

    local = vault / 'Work' / '1on1.md'
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_text('# 1:1\n\n## Agenda\n\n- old\n\n## Notes\n\nkeep\n', encoding='utf-8')
    lv = ['--vault', str(vault)]
    code, out, _ = run('shared_doc.py', 'next', str(local), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda',
                       '--expected', 'nothash', *lv)
    check('local refuses a changed page', code == 1 and 'old' in local.read_text(encoding='utf-8'), out)
    code, out, _ = run('shared_doc.py', 'next', str(local), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda', *lv)
    check('local write', code == 0 and local.read_text(encoding='utf-8') == '# 1:1\n\n## Agenda\n\n- one\n- two\n\n## Notes\n\nkeep\n',
          local.read_text(encoding='utf-8'))
    code, out, _ = run('shared_doc.py', 'next', str(local), '--section', 'Agenda', '--content', str(two), '--allowed', 'Agenda', *lv)
    check('local done', code == 0 and out['done'] is True, out)
    code, out, _ = run('shared_doc.py', 'guide', str(local), '--version', '1', '--content', str(guide), *lv)
    text = local.read_text(encoding='utf-8')
    check('local guide added', out['status'] == 'missing' and text.endswith('## Agent guide\n\nAdd your topics under Their topics.\nguide-version: 1\n'), text)
    code, out, _ = run('shared_doc.py', 'guide', str(local), '--version', '1', '--content', str(guide), *lv)
    check('local guide current', out == {'done': True, 'status': 'current', 'version': 1}, out)
    code, out, _ = run('shared_doc.py', 'guide', str(local), '--version', '2', '--content', str(guide), *lv)
    check('local guide outdated', out['status'] == 'outdated' and 'guide-version: 2' in local.read_text(encoding='utf-8'), out)
    outside = t / 'outside.md'
    outside.write_text('## Agenda\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'sections', str(outside), *lv)
    check('local refuses a page outside the vault', code == 1, out)
    insert_tests(t, vault)


def insert_tests(t, vault):
    lv = ['--vault', str(vault)]
    occ = t / 'occ.md'
    occ.write_text('# Week of 2026-12-21\n\n## Goals\n\n- G01 Ship (carried from 2026-12-14)\n\n## Notes\n', encoding='utf-8')
    rec = vault / 'Work' / 'rec.md'
    rec.write_text('# 2026\n\n## Goal tracker\n\n- G01\n\n## Week of 2026-12-14\n\n### Notes\n\nold\n\n# Agent guide\n\ntext\n',
                   encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--before', '2026 > Week of 2026-12-14',
                       '--allowed', '2026', *lv)
    text = rec.read_text(encoding='utf-8')
    check('insert before (local)', code == 0 and text.index('## Week of 2026-12-21') < text.index('## Week of 2026-12-14')
          and '### Goals\n\n- G01 Ship (carried from 2026-12-14)\n\n### Notes\n\n## Week of 2026-12-14' in text, text)
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--before', '2026 > Week of 2026-12-14',
                       '--allowed', '2026', *lv)
    check('insert is done when present', code == 0 and out.get('done') is True, out)
    occ.write_text('# Week of 2026-12-28\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--into', '2026', '--allowed', 'Agent guide', *lv)
    check('insert refused outside owned sections', code == 1, out)
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--after', '2026 > Goal tracker', '--allowed', '2026', *lv)
    text = rec.read_text(encoding='utf-8')
    check('insert after a subtree (local)', code == 0 and text.index('- G01\n') < text.index('## Week of 2026-12-28') < text.index('## Week of 2026-12-21'), text)
    occ.write_text('# 2027\n\n## Goal tracker\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--before', '2026', '--allowed', '2027', *lv)
    text = rec.read_text(encoding='utf-8')
    check('insert a year first (local)', code == 0 and text.startswith('# 2027\n\n## Goal tracker\n\n# 2026'), text)
    occ.write_text('# Notes only\n- a\n## Too\n# Second top\n', encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(rec), '--outline', str(occ), '--end', '--allowed', 'Notes only', *lv)
    check('insert refuses two top headings', code == 1, out)

    occ.write_text('# Week of 2026-12-21\n\n## Goals\n\n- G01 Ship\n', encoding='utf-8')
    doc = gdoc([('2026', 'HEADING_1', False), ('Week of 2026-12-14', 'HEADING_2', False), ('old', 'NORMAL_TEXT', False)])
    g = t / 'gi.json'
    g.write_text(json.dumps(doc), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(g), '--outline', str(occ), '--into', '2026', '--allowed', '2026')
    reqs = out['call']['requests'] if code == 0 else []
    check('gdoc insert into', code == 0 and reqs[0]['insertText'] == {'location': {'index': 6}, 'text': 'Week of 2026-12-21\nGoals\nG01 Ship\n'}
          and reqs[1]['updateParagraphStyle']['paragraphStyle']['namedStyleType'] == 'HEADING_2'
          and reqs[2]['updateParagraphStyle']['paragraphStyle']['namedStyleType'] == 'HEADING_3'
          and reqs[-1]['createParagraphBullets']['range'] == {'startIndex': 31, 'endIndex': 39}
          and out['call']['writeControl'] == {'requiredRevisionId': 'r1'}, reqs)
    code, out, _ = run('shared_doc.py', 'insert', str(g), '--outline', str(occ), '--end', '--allowed', 'Week of 2026-12-21')
    reqs = out['call']['requests'] if code == 0 else []
    check('gdoc insert at end', code == 0 and reqs[0]['insertText']['location'] == {'index': 28}
          and reqs[0]['insertText']['text'].startswith('\nWeek of') and reqs[1]['updateParagraphStyle']['range']['startIndex'] == 29, reqs)
    cf = t / 'ci.json'
    cf.write_text(json.dumps({'id': '7', 'title': 'T', 'version': {'number': 1},
                              'body': {'storage': {'value': '<h1>2026</h1><h2>Week of 2026-12-14</h2><p>old</p>'}}}), encoding='utf-8')
    code, out, _ = run('shared_doc.py', 'insert', str(cf), '--outline', str(occ), '--into', '2026', '--allowed', '2026')
    check('confluence insert into', code == 0 and out['call']['body'] ==
          '<h1>2026</h1><h2>Week of 2026-12-21</h2><h3>Goals</h3><ul><li>G01 Ship</li></ul><h2>Week of 2026-12-14</h2><p>old</p>', out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        vault = Path(tmp) / 'vault'
        c = vault / 'Contacts'
        c.mkdir(parents=True)
        (vault / '2b-instructions.md').write_text('# test\n', encoding='utf-8')
        (vault / 'Ghost Team.md').write_text('# a team page\n', encoding='utf-8')
        (c / '_Template.md').write_text(page({'ids': '[]'}), encoding='utf-8')
        (c / 'Sam Lee.md').write_text(page({'ids': '[email:sam@example.com]  # primary', 'manager': '"[[Ana Diaz]]"',
                                            'roles': '[qa-engineer]', 'timezone': 'America/Los_Angeles',
                                            'working-hours': 'mon-thu 08:00-16:00', 'time-off': '["2026-12-29..2027-01-01"]',
                                            'teams': '["[[Missing Team]]"]'}), encoding='utf-8')
        with open(c / 'Ana Diaz.md', 'w', encoding='utf-8', newline='') as f:
            f.write(page({'ids': '[email:ana@example.com]', 'roles': '[qa-engineer]'}).replace('\n', '\r\n'))
        (c / 'Bo Park.md').write_text(page({'ids': '\n  - email:sam@example.com', 'ids-unverified': '[chat:bo]', 'roles': '[dev]',
                                            'person-status': 'former'}), encoding='utf-8')
        cfg = vault / '_2b' / 'config'
        cfg.mkdir(parents=True)
        (cfg / 'professional-base.json').write_text(json.dumps({
            'config-version': 1,
            'organization': {'internal-domains': ['example.com'], 'timezone': 'America/New_York', 'user-timezone': 'America/New_York',
                             'holidays': ['2026-12-21']},
            'roles': [{'id': 'qa-engineer', 'name': 'QA engineer', 'working-hours': 'mon-fri 07:00-15:00'}]}), encoding='utf-8')
        v = ['--vault', str(vault)]
        people_tests(vault, v)
        workhours_tests(vault, v)
        shared_doc_tests(tmp, vault)
    for f in failures:
        print('FAIL', f)
    print(f'{len(failures)} failure(s)')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
