"""People Management: each timeline person's cadence-by-cadence history, notes, flags, goal metadata, the data for
people outputs and review prep.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/people-management/scripts/people_mgmt.py <command> --vault <root>

people                             who has a timeline (timeline: true, and the user's own page), with their 1:1 series
timeline build --person P [--calendar <file>] [--since D]
                                   entries from the 1:1 series' calendar events (JSON list: start, end, event-id,
                                   status, original-start, declined-by), the library index, Cadence's run log and
                                   briefings; one entry per period at the series' cadence, never sparser
timeline snapshot --person P --dump <record> [--date D] [--checked <export>]   (D: any date in a weekly occurrence)
                                   the record's goals, open action items, topics and focus responsibilities
                                   stored on that period's entry
timeline freeze --person P [--date D]   stop the timeline (a leaver); everything is kept
note add --person P --kind K --text T --source S [--source-type T] [--citation C] [--date D] [--goals G1,G2] [--as-written] [--approved]
                                   facts (reschedule, time-off) are written directly; everything else needs --approved
note list --person P [--since D] [--kind K]
flags [--person P]                 the flags with their evidence
history --person P [--entries N]   flags, then the last entries newest first
summary --person P [--since D]     the data for a performance summary since the period start
upward [--since D]                 the data for upward talking points across timeline people
goals --person P [--dump <record> --checked <export>] | goals set --person P --goal G [--ladder-criteria "a; b"]
      [--sharing none|manager|team] [--note T]
                                   goals from the 1:1 record (Meeting Cadence) with their private metadata
review-prep --person P [--since D] [--level L] [--next-level L] [--promotion] [--items <file>]
                                   the rubric's areas with what's on record for the period; with --items, the
                                   agent's gathered items checked and arranged by area. Never a rating
view [--person P]                  regenerate <person> Timeline.md and Work/People/Team Overview.md
check                              settings, timeline people without a 1:1 series, the store (for health)

Store: Work/People/<person>/ (timeline.json, notes.json, goals.json, <person> Timeline.md); Work/People/Team Overview.md
(pages from before 6.9 named Timeline.md and Team.md are replaced).
Settings: _2b/config/people-management.json. See modules/people-management/module.md. Output is JSON on stdout.
Any command takes --now D (or --today D) for the date it treats as today. Exit codes: 0 done, 1 error or problems found, 2 usage.
"""
import json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW_DEFAULT = HERE.parents[2]
sys.path.insert(0, str(FW_DEFAULT / 'core' / 'scripts'))
import config  # noqa: E402
import store  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'people-management'
FLAGS = {'--approved', '--as-written', '--promotion'}
FACT_KINDS = ('reschedule', 'time-off')
NOTE_KINDS = ('observation', 'win', 'concern', 'feedback', 'reschedule', 'time-off', 'context', 'goal', 'raise-up')
STATUSES = ('held', 'held (moved)', 'no record', 'not held', 'declined by them', 'declined by the user', 'moved out',
            'no 1:1', 'upcoming')
MISSED = ('held (moved)', 'moved out', 'not held', 'declined by them', 'declined by the user', 'no 1:1')
CADENCE_DAYS = {'weekly': 7, 'biweekly': 14, 'monthly': 28}
REFUSED_ITEMS = ('activity-count', 'response-time', 'presence', 'comparison')
SHARING = ('none', 'manager', 'team')
PERIODS = {'month': 1, 'quarter': 3, 'half': 6, 'year': 12}


# ---------- basics ----------

TODAY = None  # --today D, for tests and backfills


def today():
    return TODAY or date.today()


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


def day(s):
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        raise VaultError(f'not a date: {s}')


def load_json_file(path):
    p = Path(path or '')
    if not p.is_file():
        raise VaultError(f'{path} is a folder, not a file' if Path(path).is_dir() else f'no file {path}')
    try:
        return json.loads(store.read_text(p, None))
    except ValueError as e:
        raise VaultError(f'{path} is not JSON: {e}')


def settings(root, fw):
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), default={}) or {}
    over = config.overrides_of(data)
    problems = config.validate(over, schema)
    if problems:
        raise VaultError(f'_2b/config/{NAME}.json has errors: ' + '; '.join(map(str, problems[:3])))
    return config.merge(config.defaults(schema), over)


def mods(fw):
    for sub in ('professional-base', 'meeting-library', 'meeting-cadence'):
        sys.path.insert(0, str(Path(fw) / 'modules' / sub / 'scripts'))
    import people as base  # noqa: E402
    import library  # noqa: E402
    import cadence  # noqa: E402
    return base, library, cadence


def person_dir(root, page):
    return Path(root) / 'Work' / 'People' / page


def truthy(v):
    return v is True or str(v).strip().lower() == 'true'


# ---------- people and series ----------

def timeline_people(root, fw):
    """{page: frontmatter} for pages with timeline: true, and the user's own page (the career record)."""
    base, _, _ = mods(fw)
    return {name: rec['fm'] for name, rec in base.people(root).items()
            if truthy(rec['fm'].get('timeline')) or truthy(rec['fm'].get('self'))}


def series_for(root, fw, page, fm):
    """The person's 1:1 series key: the page's timeline-series, else the Cadence 1:1 series that names them (for the
    user's own page, the 1:1 their manager leads)."""
    if fm.get('timeline-series'):
        return str(fm['timeline-series'])
    _, library, cadence = mods(fw)
    lmap = library.series_map(library.settings(root, fw))
    ccfg = cadence.settings(root, fw)
    want = '1on1-other-leads' if truthy(fm.get('self')) else '1on1-user-leads'
    for key, entry in (ccfg.get('series') or {}).items():
        lib = lmap.get(key) or {}
        if lib.get('type') != want or entry.get('status') == 'closed':
            continue
        pages = [p['page'] for p in entry.get('people') or []]
        if truthy(fm.get('self')) or page in pages:
            return key
    return None


def focus_of(root, fw, page, doc=None, occ=None):
    """The person's focus responsibilities (D199, D201): from the record's year section holding the occurrence, else
    from the Focus responsibilities section of their contact page (the user's own, or a 1:1 the other person leads)."""
    base, _, cadence = mods(fw)
    sec = None
    if doc and occ:
        ysec = next((s for s in doc['sections'] if s['path'] == occ['path'].split(' > ')[0]), None)
        sec = cadence.sub(doc, ysec, cadence.FOCUS) if ysec and ysec is not occ else None
    if not sec:
        rec = base.people(root).get(page)
        if rec:
            cdoc = cadence.load_doc(root, fw, str(rec['path']))
            sec = next((s for s in cdoc['sections'] if s['title'].strip().lower() == cadence.FOCUS.lower()), None)
    items, _ = cadence.parse_focus(sec)
    return [{k: i[k] for k in ('id', 'text', 'from', 'often', 'since')} for i in items]


def roles_context(root, fw, fm):
    """The person's roles as context: core responsibilities and extra criteria from each role page. What the job
    does, never a grade by itself (D91, D197): a gap is raised and coached in the 1:1 first."""
    base, _, _ = mods(fw)
    import roles  # noqa: E402
    cfg, _ = roles.settings(root, fw)
    out = []
    for r in cfg['roles']:
        if r['id'] not in base.as_list(fm.get('roles')):
            continue
        _, pg = roles.load_page(root, r)
        out.append({'id': r['id'], 'name': r['name'], 'page': roles.page_rel(r), 'references': roles.references_of(r),
                    'core': [{k: i[k] for k in ('id', 'group', 'text', 'done-when')} for i in (pg or {}).get('core') or []],
                    'criteria': [{k: i[k] for k in ('id', 'level', 'text')} for i in (pg or {}).get('criteria') or []],
                    'page-missing': pg is None})
    return out


def need_person(root, fw, page):
    ppl = timeline_people(root, fw)
    if page not in ppl:
        raise VaultError(f'{page} has no timeline: set timeline: true on Contacts/{page}.md first')
    return ppl[page]


def cadence_of(root, fw, key):
    _, _, cadence = mods(fw)
    entry = ((cadence.settings(root, fw).get('series') or {}).get(key)) or {}
    return entry.get('cadence', 'weekly')


# ---------- the store ----------

def read(root, page, name, default):
    return store.read_json(person_dir(root, page) / name, default=default) or default


def write(root, page, name, data):
    p = person_dir(root, page) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    store.write_json(p, data)


def update(root, page, name, fn):
    p = person_dir(root, page) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return store.update_json(p, fn, default={})


# ---------- timeline ----------

def period_start(d, start, step):
    return start + timedelta(days=((d - start).days // step) * step)


def cmd_timeline_build(root, fw, args):
    page = option(args, '--person')
    fm = need_person(root, fw, page)
    key = series_for(root, fw, page, fm)
    if not key:
        raise VaultError(f'{page} has no 1:1 series: add one with meeting-series, or set timeline-series on their page')
    _, library, cadence = mods(fw)
    step = CADENCE_DAYS.get(cadence_of(root, fw, key), 7)
    idx = library.index_data(root)
    held = sorted((r for r in idx.get('meetings') or [] if r.get('series') == key and r.get('status') != 'rejected'),
                  key=lambda r: str(r.get('start')))
    events = load_json_file(option(args, '--calendar')) if option(args, '--calendar') else []
    if not isinstance(events, list):
        raise VaultError('--calendar must hold a JSON list of events')
    tl = read(root, page, 'timeline.json', {})
    frozen = day(tl['frozen']) if tl.get('frozen') else None
    runs = [r for r in (store.read_json(cadence.runs_path(root, key), default={}) or {}).get('runs') or [] if r['kind'] == 'wrap']
    wrapped_days = sorted(day(r.get('held') or r['occurrence']) for r in runs)
    starts = ([day(held[0]['start'])] if held else []) + wrapped_days[:1]  # the first meeting stored or wrapped
    first = day(fm['timeline-start']) if fm.get('timeline-start') else (min(starts) if starts else None)
    if not first:
        return {'person': page, 'series': key, 'entries': 0, 'note': 'no 1:1 held or wrapped yet and no timeline-start: nothing to build'}
    now = today()
    end = min(frozen or now, now)
    since = max(day(option(args, '--since')), first) if option(args, '--since') else first
    anchor = first - timedelta(days=first.weekday()) if step == 7 else first
    wraps = {r['occurrence'] for r in runs}
    wrap_held = {r['held'] for r in runs if r.get('held')}  # the meeting's own date, when the wrap gave it
    wrap_occ = {r['occurrence'] for r in runs if not r.get('held')}
    me = None
    try:
        me = library.People(root, fw, library.settings(root, fw)).user_page()
    except (VaultError, AttributeError):
        pass
    built = []
    p0 = period_start(since, anchor, step)
    while p0 <= end + timedelta(days=step):
        p1 = p0 + timedelta(days=step)
        in_period = [r for r in held if p0 <= day(r['start']) < p1]
        evs = [e for e in events if e.get('start') and p0 <= day(e['start']) < p1]
        moved_out = [e for e in events if e.get('original-start') and p0 <= day(e['original-start']) < p1
                     and not (p0 <= day(e['start']) < p1)]
        rows = []
        for r in in_period:
            ev = next((e for e in evs if str(e.get('start'))[:10] == str(r['start'])[:10]), None)
            moved = bool(ev and ev.get('original-start') and str(ev['original-start'])[:10] != str(ev['start'])[:10])
            st = 'held (moved)' if moved else ('held' if r.get('status') in ('summarized', 'needs-summary') else 'no record')
            rows.append({'date': str(r['start'])[:10], 'status': st, 'meeting': r.get('meeting'), 'citation': r.get('meeting')})
        for e in evs:
            if any(x['date'] == str(e['start'])[:10] for x in rows):
                continue
            d = day(e['start'])
            declined = [library_name(x) for x in e.get('declined-by') or []]
            if str(e.get('status', '')).lower() == 'cancelled':
                st = 'not held'
            elif declined and me and me in declined:
                st = 'declined by the user'
            elif declined:
                st = 'declined by them'
            elif d > now:
                st = 'upcoming'
            else:
                st = 'no record'
            rows.append({'date': d.isoformat(), 'status': st, 'event-id': e.get('event-id')})
        if not rows:
            if p0 > end:
                break
            rows.append({'date': p0.isoformat(), 'status': 'moved out' if moved_out else 'no 1:1'})
        for x in rows:
            x['period'] = p0.isoformat()
            occ = cadence.occurrence_name(cadence_of(root, fw, key), day(x['date']))
            occ_d = occ.replace('Week of ', '')
            x['wrapped'] = occ_d in wraps or x['date'] in wraps or x['date'] in wrap_held
            if x['status'] == 'no record' and (x['date'] in wrap_held or occ_d in wrap_occ or x['date'] in wrap_occ):
                x['status'] = 'held'  # the prep's rule: a recorded wrap counts as held, like a recording or notes
            b = cadence.briefing_path(root, key, x['date'])
            if b.is_file():
                x['briefing'] = b.relative_to(root).as_posix()
        built += rows
        p0 = p1
    # days since the last 1:1 held before each entry: the library's held meetings and those a wrap recorded
    held_days = sorted({day(r['start']) for r in held if r.get('status') in ('summarized', 'needs-summary')}
                       | {day(x['date']) for x in built if x['status'].startswith('held')})
    for x in built:
        before = [h for h in held_days if h < day(x['date'])]
        x['days-since-held'] = (day(x['date']) - before[-1]).days if before else None

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.update(person=page, series=key, cadence=cadence_of(root, fw, key), start=first.isoformat())
        old = {(e['date'], e.get('meeting') or e.get('event-id') or ''): e for e in data.get('entries') or []}
        keep = [e for e in data.get('entries') or [] if day(e['date']) < since]
        for x in built:
            prev = old.get((x['date'], x.get('meeting') or x.get('event-id') or '')) or \
                next((e for e in data.get('entries') or [] if e['period'] == x['period'] and e.get('snapshot')
                      and x['status'].startswith('held')), {})
            for k in ('snapshot', 'notes', 'wrap'):
                if prev.get(k):
                    x[k] = prev[k]
            keep.append(x)
        data['entries'] = sorted(keep, key=lambda e: e['date'])
        data['built'] = datetime.now().isoformat(timespec='seconds')
        return data
    data = update(root, page, 'timeline.json', apply)
    render(root, fw, page)
    return {'person': page, 'series': key, 'entries': len(data['entries']),
            'statuses': {s: sum(1 for e in data['entries'] if e['status'] == s) for s in STATUSES
                         if any(e['status'] == s for e in data['entries'])}}


def library_name(x):
    return re.sub(r'\.md$', '', str(x).strip().strip('[]').split('|')[0].split('/')[-1])


def cmd_timeline_snapshot(root, fw, args):
    page = option(args, '--person')
    fm = need_person(root, fw, page)
    key = series_for(root, fw, page, fm)
    if not key:
        raise VaultError(f'{page} has no 1:1 series')
    _, _, cadence = mods(fw)
    _, lib, entry = cadence.series_of(root, fw, key)
    _, tpl = cadence.template_of(lib, entry)
    if not tpl:
        raise VaultError(f'series {key} keeps no record')
    doc = cadence.load_doc(root, fw, option(args, '--dump'))
    checked = cadence.checked_of(option(args, '--checked'))
    occs = sorted(cadence.all_occurrences(doc, tpl), key=lambda s: cadence.occ_date(s['title']))
    if not occs:
        raise VaultError('the record has no occurrence yet')
    # without --date: the newest occurrence up to today (a wrap has usually just added the next one)
    past = [o for o in occs if cadence.occ_date(o['title']) <= today()]
    occ = cadence.find_occ({'sections': occs}, day(option(args, '--date')), tpl) \
        if option(args, '--date') else (past[-1] if past else occs[-1])
    if not occ:
        raise VaultError(f'no occurrence for {option(args, "--date")} in the record')
    od = cadence.occ_date(occ['title'])
    hist = cadence.goal_history(doc, tpl, occs, checked) if tpl['year'] else []
    goals = next((gs for o, gs in hist if o is occ), [])
    snap = {'occurrence': occ['path'], 'date': od.isoformat(),
            'goals': [{'id': g['id'], 'text': g['text'], 'status': g['status'], 'target': g['target'], 'progress': g['progress'],
                       'criteria-open': [c['text'] for c in g['criteria'] if not c['done'] and not c['changed']],
                       'criteria-met': [c['text'] for c in g['criteria'] if c['done'] and not c['changed']],
                       'criteria-changed': [c['line'] for c in g['criteria'] if c['changed']]}
                      for g in goals if not g['placeholder']],
            'open-actions': [t for t, _ in cadence.items_of(cadence.sub(doc, occ, 'Action items')) if not cadence.is_done(t, od, checked)],
            'topics': [t for s in tpl['topics'] for t, _ in cadence.items_of(cadence.sub(doc, occ, s))
                       if not cadence.is_done(t, od, checked)],
            'focus': focus_of(root, fw, page, doc, occ)}
    found = {}

    def apply(data):
        data = data if isinstance(data, dict) else {}
        step = CADENCE_DAYS.get(data.get('cadence') or 'weekly', 7)
        cands = [e for e in data.get('entries') or [] if day(e['period']) <= od < day(e['period']) + timedelta(days=step)]
        if not cands:
            raise VaultError(f'no timeline entry for {od}: run timeline build first')
        e = next((x for x in cands if x['status'].startswith('held')), cands[0])
        e['snapshot'] = snap
        found['entry'] = e['date']
        return data
    update(root, page, 'timeline.json', apply)
    render(root, fw, page)
    return {'person': page, 'entry': found['entry'], 'snapshot': snap}


def cmd_timeline_freeze(root, fw, args):
    page = option(args, '--person')
    need_person(root, fw, page)
    stamp = day(option(args, '--date') or today().isoformat()).isoformat()

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data['frozen'] = stamp
        return data
    update(root, page, 'timeline.json', apply)
    render(root, fw, page)
    return {'person': page, 'frozen': stamp, 'note': 'nothing was removed; the folder may be archived later, on a yes'}


# ---------- notes ----------

def cmd_note(root, fw, action, args):
    page = option(args, '--person')
    need_person(root, fw, page)
    if action == 'list':
        notes = read(root, page, 'notes.json', {}).get('notes') or []
        since, kind = option(args, '--since'), option(args, '--kind')
        return {'person': page, 'notes': [n for n in notes if (not since or n['date'] >= day(since).isoformat())
                                          and (not kind or n['kind'] == kind)]}
    kind = option(args, '--kind')
    if kind not in NOTE_KINDS:
        raise VaultError(f'--kind must be one of {", ".join(NOTE_KINDS)}')
    text, source = (option(args, '--text') or '').strip(), (option(args, '--source') or '').strip()
    if not text or not source:
        raise VaultError('a note needs --text and --source (where it came from)')
    if kind not in FACT_KINDS and '--approved' not in args:
        raise VaultError(f'a {kind} note is a judgment: write it only after the user approves it (--approved)')
    note = {'date': day(option(args, '--date') or today().isoformat()).isoformat(), 'kind': kind, 'text': text,
            'source': source, 'citation': option(args, '--citation') or source,
            'goals': [g.strip().upper() for g in (option(args, '--goals') or '').split(',') if g.strip()],
            'as-written': '--as-written' in args, 'approved': '--approved' in args or kind in FACT_KINDS}
    if option(args, '--source-type'):
        note['source-type'] = option(args, '--source-type')

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.setdefault('next-id', 1)
        note['id'] = f'N{data["next-id"]:04d}'
        data['next-id'] += 1
        data.setdefault('notes', []).append(note)
        return data
    update(root, page, 'notes.json', apply)
    render(root, fw, page)
    return {'person': page, 'note': note}


# ---------- flags ----------

def off_days(root, fw, page, a, b):
    """Days between a and b that are holidays or the person's time off (Professional Base), skipped when counting gaps."""
    mods(fw)
    try:
        import workhours  # noqa: E402
        eff = workhours.effective(root, fw, page)
    except VaultError:
        return 0
    n, d = 0, a + timedelta(days=1)
    while d <= b:
        if d in eff['holidays'] or any(x <= d <= y for x, y in eff['time-off']):
            n += 1
        d += timedelta(days=1)
    return n


def person_flags(root, fw, page, cfg, now=None):
    now = now or today()
    tl = read(root, page, 'timeline.json', {})
    entries = [e for e in tl.get('entries') or [] if e['status'] != 'upcoming']
    fcfg = cfg['flags']
    out = []
    if not entries or tl.get('frozen'):
        return out
    step = CADENCE_DAYS.get(tl.get('cadence') or 'weekly', 7)
    if fcfg['gap']['on']:
        held = [e for e in entries if e['status'] in ('held', 'held (moved)', 'no record')]
        if held:
            last = day(held[-1]['date'])
            days = (now - last).days - off_days(root, fw, page, last, now)
            limit = step + fcfg['gap']['days'] - 7
            if days > limit:
                out.append({'flag': 'gap', 'text': f'{days} days since the last 1:1 held ({last}), over {limit}',
                            'evidence': [held[-1].get('citation') or held[-1]['date']]})
    if fcfg['moves']['on']:
        recent = entries[-fcfg['moves']['of']:]
        bad = [e for e in recent if e['status'] in MISSED]
        if len(bad) >= fcfg['moves']['count']:
            out.append({'flag': 'moves', 'text': f'{len(bad)} of the last {len(recent)} 1:1s moved, declined or skipped',
                        'evidence': [f'{e["date"]} {e["status"]}' for e in bad]})
    snaps = [e['snapshot'] for e in entries if e.get('snapshot')]
    if fcfg['stalled-goal']['on'] and snaps:
        n = fcfg['stalled-goal']['records']
        last = snaps[-n:]
        for g in last[-1]['goals']:
            if g['status'] in ('Done', 'Dropped'):
                continue
            seq = [next((x for x in s['goals'] if x['id'] == g['id']), None) for s in last]
            if g['status'] in ('At risk', 'Blocked'):
                out.append({'flag': 'goal at risk', 'text': f'{g["id"]} {g["text"]}: {g["status"]}', 'evidence': [last[-1]['occurrence']]})
            elif len(last) >= n and all(seq) and not any(x['progress'] for x in seq) and \
                    len(set(seq[-1]['criteria-met'])) <= len(set(seq[0]['criteria-met'])):
                out.append({'flag': 'stalled goal', 'text': f'{g["id"]} {g["text"]}: no progress or criterion met in {n} records',
                            'evidence': [s['occurrence'] for s in last]})
    if fcfg['carried-action']['on'] and snaps:
        n = fcfg['carried-action']['records']
        if len(snaps) >= n:
            def k(t):
                return re.sub(r'\s*\((?:carried|follow-up) from [^)]*\)', '', re.sub(r'^\[[ xX]\]\s*', '', t)).strip().lower()
            common = set(map(k, snaps[-1]['open-actions']))
            for s in snaps[-n:-1]:
                common &= set(map(k, s['open-actions']))
            for t in snaps[-1]['open-actions']:
                if k(t) in common:
                    out.append({'flag': 'carried action', 'text': f'open across {n} records: {k(t)}',
                                'evidence': [s['occurrence'] for s in snaps[-n:]]})
    return out


def cmd_flags(root, fw, args):
    cfg = settings(root, fw)
    who = [option(args, '--person')] if option(args, '--person') else sorted(timeline_people(root, fw))
    return {'flags': {p: person_flags(root, fw, p, cfg) for p in who}}


# ---------- outputs ----------

def period_start_of(cfg):
    now = today()
    months = PERIODS[cfg['summary-period']]
    m0 = ((now.month - 1) // months) * months + 1
    return date(now.year, m0, 1)


def cmd_history(root, fw, args):
    page = option(args, '--person')
    need_person(root, fw, page)
    cfg = settings(root, fw)
    n = int(option(args, '--entries') or cfg['history-entries'])
    tl = read(root, page, 'timeline.json', {})
    notes = read(root, page, 'notes.json', {}).get('notes') or []
    entries = [e for e in tl.get('entries') or [] if e['status'] != 'upcoming'][-n:][::-1]
    for e in entries:
        e['notes'] = [x for x in notes if x['date'][:10] >= e['period'] and x['date'][:10] < (day(e['period']) + timedelta(
            days=CADENCE_DAYS.get(tl.get('cadence') or 'weekly', 7))).isoformat()]
    return {'person': page, 'flags': person_flags(root, fw, page, cfg), 'entries': entries, 'frozen': tl.get('frozen')}


def goal_moves(snaps):
    """How each goal moved across snapshots: first and last status, criteria met in between, changes with reasons."""
    out = {}
    for s in snaps:
        for g in s['goals']:
            r = out.setdefault(g['id'], {'id': g['id'], 'text': g['text'], 'from-status': g['status'], 'first-seen': s['date'],
                                         'met': [], 'changed': [], 'progress': []})
            r.update(text=g['text'], status=g['status'], open=g['criteria-open'], target=g['target'])
            r['met'] = sorted(set(r['met']) | set(g['criteria-met']))
            r['changed'] = sorted(set(r['changed']) | set(g['criteria-changed']))
            r['progress'] += [f'{s["date"]}: {p}' for p in g['progress']]
    return list(out.values())


def focus_moves(snaps):
    """Focus responsibilities added and dropped across snapshots, with the date each was first and last seen."""
    seen, out = {}, []
    for sn in snaps:
        ids = set()
        for f in sn.get('focus') or []:
            ids.add(f['id'])
            if f['id'] not in seen:
                seen[f['id']] = f
                out.append({'id': f['id'], 'text': f['text'], 'from': f['from'], 'added': f.get('since') or sn['date']})
        for o in out:
            if o['id'] not in ids and 'dropped' not in o and o['added'] <= sn['date']:
                o['dropped'] = sn['date']
    return out


def cmd_summary(root, fw, args):
    page = option(args, '--person')
    fm = need_person(root, fw, page)
    cfg = settings(root, fw)
    since = day(option(args, '--since')) if option(args, '--since') else period_start_of(cfg)
    tl = read(root, page, 'timeline.json', {})
    entries = [e for e in tl.get('entries') or [] if day(e['date']) >= since and e['status'] != 'upcoming']
    notes = [n for n in read(root, page, 'notes.json', {}).get('notes') or [] if n['date'] >= since.isoformat()]
    snaps = [e['snapshot'] for e in entries if e.get('snapshot')]
    return {'person': page, 'since': since.isoformat(), 'series': tl.get('series'),
            'cadence': {'periods': len(entries), **{s: sum(1 for e in entries if e['status'] == s) for s in STATUSES
                                                     if any(e['status'] == s for e in entries)}},
            'goals': goal_moves(snaps), 'notes': {k: [n for n in notes if n['kind'] == k] for k in NOTE_KINDS
                                                  if any(n['kind'] == k for n in notes)},
            'flags': person_flags(root, fw, page, cfg),
            'roles': roles_context(root, fw, fm), 'focus': focus_of(root, fw, page) if not snaps else snaps[-1].get('focus', []),
            'focus-moves': focus_moves(snaps),
            'also-read': [f'library.py query --person "{page}" --since {since}', f'tracker.py list --person "{page}" (when enabled)'],
            'career-record': truthy(fm.get('self'))}


def cmd_upward(root, fw, args):
    cfg = settings(root, fw)
    since = day(option(args, '--since')) if option(args, '--since') else today() - timedelta(days=14)
    out = []
    for page, fm in sorted(timeline_people(root, fw).items()):
        if truthy(fm.get('self')):
            continue
        notes = [n for n in read(root, page, 'notes.json', {}).get('notes') or []
                 if n['date'] >= since.isoformat() and n['kind'] in ('win', 'concern', 'raise-up')]
        for n in notes:
            if n.get('source-type') == '1on1' or '1on1' in str(n.get('source')):
                n['sensitive'] = 'from a 1:1: raise only in the user\'s own words, never quoted or attributed'
        flags = person_flags(root, fw, page, cfg)
        if notes or flags:
            out.append({'person': page, 'flags': flags, 'notes': notes})
    return {'since': since.isoformat(), 'people': out, 'also-read': ['tracker.py list --type raise (when enabled)']}


# ---------- goals ----------

def cmd_goals(root, fw, action, args):
    page = option(args, '--person')
    fm = need_person(root, fw, page)
    if action == 'set':
        gid = (option(args, '--goal') or '').upper()
        if not re.fullmatch(r'G\d+', gid):
            raise VaultError('--goal must be a goal ID such as G2')
        sharing = option(args, '--sharing')
        if sharing and sharing not in SHARING:
            raise VaultError(f'--sharing must be one of {", ".join(SHARING)}')

        def apply(data):
            data = data if isinstance(data, dict) else {}
            g = data.setdefault('goals', {}).setdefault(gid, {'ladder-criteria': [], 'sharing': 'none', 'notes': []})
            if option(args, '--ladder-criteria') is not None:
                g['ladder-criteria'] = [x.strip() for x in option(args, '--ladder-criteria').split(';') if x.strip()]
            if sharing:
                g['sharing'] = sharing
            if option(args, '--note'):
                g['notes'].append({'date': today().isoformat(), 'text': option(args, '--note')})
            return data
        data = update(root, page, 'goals.json', apply)
        return {'person': page, 'goal': gid, 'metadata': data['goals'][gid]}
    meta = read(root, page, 'goals.json', {}).get('goals') or {}
    if option(args, '--dump'):
        key = series_for(root, fw, page, fm)
        _, _, cadence = mods(fw)
        r = cadence.cmd_goals(root, fw, key, option(args, '--dump'), None, None, option(args, '--checked'))
        goals = r['goals']
    else:
        snaps = [e['snapshot'] for e in read(root, page, 'timeline.json', {}).get('entries') or [] if e.get('snapshot')]
        goals = snaps[-1]['goals'] if snaps else []
    for g in goals:
        g['private'] = meta.get(g['id'], {'ladder-criteria': [], 'sharing': 'none', 'notes': []})
    return {'person': page, 'goals': goals, 'source': 'the 1:1 record' if option(args, '--dump') else 'the latest snapshot'}


# ---------- review prep ----------

def cmd_review_prep(root, fw, args):
    page = option(args, '--person')
    fm = need_person(root, fw, page)
    cfg = settings(root, fw)
    since = day(option(args, '--since')) if option(args, '--since') else period_start_of(cfg)
    rub = cfg['rubric']
    level = option(args, '--level') or fm.get('level') or ''
    nxt = option(args, '--next-level') or ''
    if not nxt and level and level in rub['levels']:
        i = rub['levels'].index(level)
        nxt = rub['levels'][i + 1] if i + 1 < len(rub['levels']) else ''
    refs = cfg['references']
    areas = [{'id': a['id'], 'name': a['name'], 'current': (a.get('expectations') or {}).get(level, ''),
              'next': (a.get('expectations') or {}).get(nxt, ''), 'evidence': [], 'counter': []} for a in rub['areas']]
    tl = read(root, page, 'timeline.json', {})
    entries = [e for e in tl.get('entries') or [] if day(e['date']) >= since and e['status'] != 'upcoming']
    notes = [n for n in read(root, page, 'notes.json', {}).get('notes') or [] if n['date'] >= since.isoformat()]
    coaching = [n for n in read(root, page, 'notes.json', {}).get('notes') or [] if n['kind'] in ('concern', 'feedback')]
    refused = []
    if option(args, '--items'):
        items = load_json_file(option(args, '--items'))
        by_id = {a['id']: a for a in areas}
        for it in items if isinstance(items, list) else []:
            why = None
            if it.get('signal') in REFUSED_ITEMS:
                why = 'activity counts, response times, presence and comparisons between people are never evidence'
            elif not (it.get('source') and it.get('citation') and it.get('date')):
                why = 'each item needs its source, citation and date'
            elif day(it['date']) < since:
                why = f'outside the period (since {since})'
            elif it.get('area') not in by_id:
                why = f'no rubric area {it.get("area")}'
            if why:
                refused.append({'item': it.get('text'), 'reason': why})
                continue
            row = {k: it.get(k) for k in ('text', 'source', 'citation', 'date', 'kind')}
            row['kind'] = row['kind'] if row['kind'] in ('outcome', 'level') else 'outcome'
            if it.get('as-written'):
                row['as-written'] = True
            by_id[it['area']]['counter' if it.get('counter') else 'evidence'].append(row)
    for a in areas:
        a['nothing-found'] = not a['evidence'] and not a['counter']
        if a['nothing-found'] or a['counter']:
            a['earlier-coaching'] = [n for n in coaching if a['name'].lower() in n['text'].lower() or a['id'] in n.get('areas', [])]
    snaps = [e['snapshot'] for e in entries if e.get('snapshot')]
    rubric_from = ('company: read ' + refs['rubric'] + ' live and cite it') if refs.get('rubric') else \
        ('configured' if rub.get('name') != 'fallback' else 'the fallback rubric (D130 levels; set your own in settings)')
    return {'person': page, 'since': since.isoformat(), 'promotion': '--promotion' in args, 'level': level, 'next-level': nxt,
            'rubric': {'from': rubric_from, 'name': rub.get('name'), 'meanings': rub.get('meanings'),
                       'ladder': refs.get('ladder') or None},
            'areas': areas, 'refused': refused,
            'context': {'goals': goal_moves(snaps), 'cadence': {s: sum(1 for e in entries if e['status'] == s) for s in STATUSES
                                                               if any(e['status'] == s for e in entries)},
                        'flags': person_flags(root, fw, page, cfg), 'notes': notes,
                        'roles': roles_context(root, fw, fm),
                        'focus': focus_of(root, fw, page) if not snaps else snaps[-1].get('focus', []),
                        'focus-moves': focus_moves(snaps),
                        'roles-note': 'roles say what the job does; the rubric or ladder says how well and at what scope. '
                                      'A gap against a role or focus responsibility is never a grade by itself'},
            'gather': [f'library.py query --person "{page}" --since {since}', f'tracker.py list --person "{page}" (when enabled)',
                       'the 1:1 record\'s goal blocks (cadence.py goals)', 'notes and timeline above'],
            'never': ['a rating or a score', 'a readiness call', 'an average across areas', 'review text',
                      'activity counts, response times or presence', 'comparisons between people'],
            'career-record': truthy(fm.get('self'))}


# ---------- views ----------

def render(root, fw, page):
    tl = read(root, page, 'timeline.json', {})
    notes = read(root, page, 'notes.json', {}).get('notes') or []
    if not tl.get('entries') and not notes and not timeline_page(root, page).is_file():
        render_team(root, fw)
        return  # nothing to show yet: no empty page
    try:
        cfg = settings(root, fw)
        flags = person_flags(root, fw, page, cfg)
    except VaultError:
        flags = []
    p = timeline_page(root, page)
    lines = page_head(p, 'people-timeline') + [f'person: "[[{page}]]"', 'visibility: private', '---', '', f'# {page} Timeline', '',
             f'Private: written by `people_mgmt.py`; do not edit. Series: {tl.get("series") or "none"}'
             + (f'. Frozen {tl["frozen"]}.' if tl.get('frozen') else '.'), '', '## Flags', '']
    lines += [f'- **{f["flag"]}:** {f["text"]}' for f in flags] or ['None.']
    lines += ['', '## Timeline', '', '| Date | 1:1 | Days since held | Goals | Open actions | Briefing |', '|---|---|---|---|---|---|']
    for e in reversed(tl.get('entries') or []):
        s = e.get('snapshot') or {}
        goals = '; '.join(f'{g["id"]} {g["status"] or "?"} ({len(g["criteria-met"])}/{len(g["criteria-met"]) + len(g["criteria-open"])})'
                          for g in s.get('goals') or [])
        lines.append(f'| {e["date"]} | {e["status"]} | {"" if e.get("days-since-held") is None else e["days-since-held"]} | {goals} '
                     f'| {len(s.get("open-actions") or []) if s else ""} | {briefing_link(e.get("briefing"))} |')
    lines += ['', '## Notes', '']
    lines += [f'- {n["date"]} **{n["kind"]}**: {n["text"]}' + (' (as written)' if n.get('as-written') else '') + f' ({n["citation"]})'
              for n in reversed(notes)] or ['None.']
    p.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(p, '\n'.join(lines) + '\n')
    drop_old(person_dir(root, page) / 'Timeline.md', 'people-timeline')
    render_team(root, fw)


def briefing_link(rel):
    """A briefing's path as a link (named by its file, which is unique), or empty."""
    return f'[[{Path(rel).stem}]]' if rel else ''


def timeline_page(root, page):
    """<person> Timeline.md: page names stay unique across the vault (Obsidian links ignore folders and case)."""
    return person_dir(root, page) / f'{page} Timeline.md'


def team_page(root):
    return Path(root) / 'Work' / 'People' / 'Team Overview.md'


def page_head(p, kind):
    """The kernel's frontmatter in order, keeping the page's created date; the caller adds its fields and ---."""
    m = re.search(r'^created: (\S+)$', store.read_text(p), re.M) if Path(p).is_file() else None
    now = today().isoformat()
    return ['---', f'type: {kind}', f'created: {m[1] if m else now}', f'updated: {now}', f'tags: [type/{kind}, status/active]', 'aliases: []']


def drop_old(p, kind):
    """Remove a page an earlier version generated under the old generic name, if it's still the generated one."""
    try:
        if Path(p).is_file() and re.search(rf'^type: {kind}$', store.read_text(p), re.M):
            Path(p).unlink()
    except OSError:
        pass


def render_team(root, fw):
    try:
        cfg = settings(root, fw)
    except VaultError:
        return
    rows, flagged = [], []
    for page, fm in sorted(timeline_people(root, fw).items()):
        tl = read(root, page, 'timeline.json', {})
        past = [e for e in tl.get('entries') or [] if e['status'] != 'upcoming']
        for f in person_flags(root, fw, page, cfg):
            flagged.append(f'- [[{page}]] **{f["flag"]}:** {f["text"]}')
        last = past[-1] if past else None
        rows.append(f'| [[{page}]] | {last["date"] if last else ""} | {last["status"] if last else "no entries"} | '
                    f'{"frozen " + tl["frozen"] if tl.get("frozen") else ("career record" if truthy(fm.get("self")) else "")} |')
    p = team_page(root)
    lines = page_head(p, 'people-team') + ['visibility: private', '---', '', '# Team Overview', '', 'Private: written by `people_mgmt.py`; do not edit.', '',
             '## Flags', ''] + (flagged or ['None.']) + ['', '## People', '', '| Person | Last entry | 1:1 | Record |', '|---|---|---|---|'] + rows
    p.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(p, '\n'.join(lines) + '\n')
    drop_old(Path(root) / 'Work' / 'People' / 'Team.md', 'people-team')


def cmd_view(root, fw, args):
    who = [option(args, '--person')] if option(args, '--person') else sorted(timeline_people(root, fw))
    for p in who:
        render(root, fw, p)
    render_team(root, fw)
    return {'rendered': [p for p in who if timeline_page(root, p).is_file()], 'team': team_page(root).relative_to(root).as_posix()}


def cmd_people(root, fw):
    return {'people': [{'page': p, 'series': series_for(root, fw, p, fm), 'career-record': truthy(fm.get('self')),
                        'frozen': read(root, p, 'timeline.json', {}).get('frozen')}
                       for p, fm in sorted(timeline_people(root, fw).items())]}


def cmd_check(root, fw):
    problems, notes = [], []
    try:
        settings(root, fw)
    except VaultError as e:
        return {'problems': [str(e)], 'notes': []}, 1
    for p, fm in sorted(timeline_people(root, fw).items()):
        try:
            key = series_for(root, fw, p, fm)
        except VaultError as e:
            problems.append(str(e))
            continue
        frozen = read(root, p, 'timeline.json', {}).get('frozen')
        if not key and not frozen:
            (notes if truthy(fm.get('self')) else problems).append(f'{p}: a timeline person with no 1:1 series')
    for d in (Path(root) / 'Work' / 'People').glob('*/'):
        if d.is_dir() and not (Path(root) / 'Contacts' / f'{d.name}.md').is_file():
            notes.append(f'Work/People/{d.name}/ has no contact page')
    return {'problems': problems, 'notes': notes}, 1 if problems else 0


# ---------- main ----------

def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def need(args, *names):
    missing = [n for n in names if not option(args, n)]
    if missing:
        emit({'error': f'needs {", ".join(missing)}'}, 2)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    cmds = ('people', 'timeline', 'note', 'flags', 'history', 'summary', 'upward', 'goals', 'review-prep', 'view', 'check')
    if not argv or argv[0] not in cmds:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    cmd, args = argv[0], argv[1:]
    global TODAY
    try:
        if option(args, '--now') or option(args, '--today'):
            TODAY = day(option(args, '--now') or option(args, '--today'))
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        if cmd == 'people':
            emit(cmd_people(root, fw))
        if cmd == 'timeline':
            if not pos or pos[0] not in ('build', 'snapshot', 'freeze'):
                emit({'error': 'timeline needs build, snapshot or freeze'}, 2)
            need(args, '--person')
            if pos[0] == 'snapshot':
                need(args, '--dump')
            emit({'build': cmd_timeline_build, 'snapshot': cmd_timeline_snapshot, 'freeze': cmd_timeline_freeze}[pos[0]](root, fw, args))
        if cmd == 'note':
            if not pos or pos[0] not in ('add', 'list'):
                emit({'error': 'note needs add or list'}, 2)
            need(args, '--person')
            emit(cmd_note(root, fw, pos[0], args))
        if cmd == 'flags':
            emit(cmd_flags(root, fw, args))
        if cmd in ('history', 'summary', 'review-prep'):
            need(args, '--person')
            emit({'history': cmd_history, 'summary': cmd_summary, 'review-prep': cmd_review_prep}[cmd](root, fw, args))
        if cmd == 'upward':
            emit(cmd_upward(root, fw, args))
        if cmd == 'goals':
            need(args, '--person')
            emit(cmd_goals(root, fw, pos[0] if pos else 'show', args))
        if cmd == 'view':
            emit(cmd_view(root, fw, args))
        if cmd == 'check':
            emit(*cmd_check(root, fw))
    except (VaultError, store.LockTimeout, OSError, ValueError) as e:
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
