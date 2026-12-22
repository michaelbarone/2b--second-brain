"""Meeting Cadence: the day's plan, occurrences with carried items, the topic check, goal trackers, section maps,
the work review, briefings, the run log, ceremony topics and project closing.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/meeting-cadence/scripts/cadence.py <command> --vault <root>

plan --calendar <file> [--date D | --next-week] [--series K]
                         which series meet (calendar events as a JSON list: title, start, end, event-id,
                         recurring-id, attendees): occurrence name, window, last wrapped, sub-meeting, trigger times
occurrence --series K --date D [--dump <doc>] [--out <file>]
                         the new occurrence's outline with goals and open items carried, where to insert it, the
                         sections the agent may write; a missing year section comes first
carry --series K --date D --dump <doc> [--decisions <file> --next D | --missed --next D] [--out <file>]
                         the open topics of occurrence D to sort; with decisions, the next occurrence's topic lines
goals --series K --dump <doc> [--year Y] [--out <file>]
                         the goal tracker lines rebuilt from the year's occurrences
section-map propose|save|check --series K --dump <doc> [--map <file>]
                         whose each section is in a document the other person leads; check refuses a changed layout
work-review --series K --items <file> [--since D] [--out <file>]
                         the work review lines from tracker results, with priority codes and flags
briefing save|show --series K --date D [--file <file>]
run record --series K --kind prep|check|wrap --occurrence D [--note T] | run last --series K
topics add --file F | event --id T --kind K [--note T] [--date D] | action --id T --owner O --text X [--due D]
       | action-set --id T --n N --status S | status --id T --to S | list [--status S]   (each with --series K)
project close --series K  the closing checklist for a project and every series it holds
guide [--out <file>]      the 1:1 agent guide text and its version, for shared_doc.py guide
review add --file F | list [--all] | decide [--approve N,..] [--dismiss N,..] [--done N,..] | clean [--file F]
       | clear [--all --yes] | archive --ids N,..
                         Wrap Review: proposals from wraps waiting for the user, in Work/Cadence/Wrap Review.md
check                     settings, library series, people, metrics and section maps (for health)

<doc> is what shared_doc.py reads: a Google Docs or Confluence dump, or a local .md page in the vault.
Settings: _2b/config/meeting-cadence.json. See modules/meeting-cadence/module.md. Output is JSON on stdout.
Exit codes: 0 done, 1 error or problems found, 2 usage.
"""
import hashlib, json, re, sys
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW_DEFAULT = HERE.parents[2]
sys.path.insert(0, str(FW_DEFAULT / 'core' / 'scripts'))
import config  # noqa: E402
import store  # noqa: E402
import visibility  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402

NAME = 'meeting-cadence'
TYPES = ('1on1-user-leads', '1on1-other-leads', 'standing-group', 'project', 'ceremony')
FLAGS = {'--next-week', '--missed', '--all', '--yes'}
REVIEW_KINDS = ('tracker-item', 'record-update', 'goal-update', 'carried-topic', 'thread-note', 'message-draft',
                'audience-preference', 'ceremony-topic', 'follow-up')
GUIDE_VERSION = 1
DONE = re.compile(r'^\s*(\[x\]|\u2705|~~|done:|done\b)', re.I)
GOAL = re.compile(r'^(G\d+)\s+(.*?)\s*(?:\(([^()]*:[^()]*)\))?\s*$')
CARRIED = re.compile(r'\s*\((?:carried|follow-up) from (\d{4}-\d\d-\d\d)\)')
OCC = re.compile(r'^(?:Week of )?(\d{4}-\d\d-\d\d)\b')
YEAR = re.compile(r'^\d{4}$')

# Record templates (modules/meeting-cadence/templates.md describes them). carry: source -> (target, mode)
TEMPLATES = {
    '1on1': {'year': True, 'sections': ['Their topics', 'My topics', 'Goals', 'Action items', 'Notes'],
             'owned': ['My topics', 'Goals', 'Action items', 'Notes', 'Work review'], 'topics': ['Their topics', 'My topics'],
             'carry': {'Goals': ('Goals', 'goals'), 'Action items': ('Action items', 'open')}},
    '1on1-own-doc': {'year': True, 'sections': ['Their topics', 'My topics', 'Support needed', 'Feedback requested', 'Goals',
                                                'Action items', 'Notes'],
                     'owned': ['My topics', 'Support needed', 'Feedback requested', 'Goals', 'Action items', 'Notes'],
                     'topics': ['Their topics', 'My topics'],
                     'carry': {'Goals': ('Goals', 'goals'), 'Action items': ('Action items', 'open')}},
    'project': {'year': False, 'sections': ['Goals and milestones', 'Status since last time', 'Decisions', 'Risks and blockers',
                                            'Action items', 'Open questions', 'Notes'],
                'owned': ['Goals and milestones', 'Status since last time', 'Decisions', 'Risks and blockers', 'Action items',
                          'Open questions', 'Notes', 'Work review'], 'topics': [],
                'carry': {'Goals and milestones': ('Goals and milestones', 'goals'), 'Risks and blockers': ('Risks and blockers', 'open'),
                          'Action items': ('Action items', 'open'), 'Open questions': ('Open questions', 'open')}},
    'standup': {'year': False, 'sections': ['Since last time', 'Next', 'Blockers', 'Action items'],
                'owned': ['Since last time', 'Next', 'Blockers', 'Action items', 'Work review'], 'topics': [],
                'carry': {'Blockers': ('Blockers', 'open'), 'Action items': ('Action items', 'open')}},
    'retro': {'year': False, 'sections': ['Action review', '<columns>', 'Agreed actions'], 'owned': ['Action review', 'Agreed actions'],
              'topics': [], 'carry': {'Agreed actions': ('Action review', 'open')}},
    'architecture-review': {'year': False, 'sections': ['Proposals', 'Questions and concerns', 'Decisions', 'Follow-ups'],
                            'owned': ['Proposals', 'Questions and concerns', 'Decisions', 'Follow-ups'], 'topics': [],
                            'carry': {'Follow-ups': ('Follow-ups', 'open')}},
    'planning': {'year': False, 'sections': ['Last period and carry-over', 'Capacity', 'Goal', 'Candidate items',
                                             'Dependencies and risks', 'Commitment', 'Open questions and actions'],
                 'owned': ['Last period and carry-over', 'Capacity', 'Goal', 'Candidate items', 'Dependencies and risks',
                           'Commitment', 'Open questions and actions'], 'topics': [],
                 'carry': {'Open questions and actions': ('Open questions and actions', 'open')}},
}
RETRO_DEFAULT = ['Continue', 'Stop', 'Puzzle']
PRESETS = {
    'p0-p6': [('P0', ['p0', 'blocker'], False), ('P1', ['p1', 'highest', 'critical'], False), ('P2', ['p2', 'high'], False),
              ('P3', ['p3', 'medium'], False), ('P4', ['p4', 'low'], False), ('P5', ['p5', 'lowest'], False),
              ('P6', ['p6', 'on hold', 'on-hold'], True)],
    'critical-low': [('Critical', ['critical', 'blocker', 'highest', 'p0', 'p1'], False), ('High', ['high', 'p2'], False),
                     ('Medium', ['medium', 'p3'], False), ('Low', ['low', 'lowest', 'p4', 'p5'], False),
                     ('On hold', ['on hold', 'on-hold', 'p6'], True)],
}
TOPIC_EVENTS = ('raised', 'discussed', 'deferred', 'followed-up', 'note')
TOPIC_STATUS = ('open', 'actions', 'looks-done', 'done', 'dropped')
GUIDE = """This document is shared between the two of you for your 1:1s. If you use an AI agent with it, these are its rules.
- Your agent may write in Their topics (your topics), update goal progress and status in Goals, add and tick your own items in Action items, and add notes marked as coming from your agent.
- Your agent must never change My topics, the Work review, the Goal tracker, the section structure, markers, or any past occurrence.
- Each occurrence is a section named Week of <Monday> (or a date), newest first, inside a section per year.
- Mark a finished action item by starting it with [x]; finished items are not carried to the next occurrence.
- Goals use the form G<number> <goal> (status: on-track, at-risk, blocked, done or dropped; target: YYYY-MM-DD)."""


# ---------- basics ----------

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


def when(s):
    try:
        return datetime.fromisoformat(str(s))
    except ValueError:
        raise VaultError(f'not a date and time: {s}')


def load_json_file(path):
    p = Path(path or '')
    if not p.is_file():
        raise VaultError(f'no file {path}')
    try:
        return json.loads(p.read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise VaultError(f'{path} is not JSON: {e}')


def write_out(path, lines):
    if path:
        Path(path).write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    return path


def settings(root, fw):
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), default={}) or {}
    over = config.overrides_of(data)
    problems = config.validate(over, schema)
    if problems:
        raise VaultError(f'_2b/config/{NAME}.json has errors: ' + '; '.join(map(str, problems[:3])))
    return config.merge(config.defaults(schema), over)


def modules(fw):
    for sub in ('meeting-library', 'professional-base'):
        sys.path.insert(0, str(Path(fw) / 'modules' / sub / 'scripts'))
    import library  # noqa: E402
    import shared_doc  # noqa: E402
    return library, shared_doc


def series_of(root, fw, key):
    """(cadence settings, library series, cadence series entry); refuses a key that isn't a Cadence series."""
    library, _ = modules(fw)
    cfg = settings(root, fw)
    lib = library.series_map(library.settings(root, fw)).get(key)
    if not lib:
        raise VaultError(f'no Meeting Library series {key}: add it with meeting-series first')
    if lib.get('type') not in TYPES:
        raise VaultError(f'series {key} is of type {lib.get("type")}, which has no prep')
    entry = (cfg.get('series') or {}).get(key) or {}
    return cfg, lib, entry


def template_of(lib, entry):
    name = entry.get('template')
    if not name:
        t = lib.get('type')
        if t == '1on1-user-leads':
            name = '1on1'
        elif t == '1on1-other-leads':
            name = '1on1-own-doc'
        elif t == 'project':
            name = 'standup' if entry.get('variant') == 'standup' else 'project'
        elif t == 'ceremony':
            name = entry.get('kind') if entry.get('kind') in TEMPLATES else 'retro'
        else:
            return None, None
    if name not in TEMPLATES:
        raise VaultError(f'unknown template {name}')
    tpl = dict(TEMPLATES[name])
    if name == 'retro':
        cols = entry.get('format') or RETRO_DEFAULT
        tpl['sections'] = [c for s in tpl['sections'] for c in (cols if s == '<columns>' else [s])]
    return name, tpl


def work_review_on(lib, entry, cfg):
    if 'work-review' in entry:
        return bool(entry['work-review'])
    return lib.get('type') in ('1on1-user-leads', 'project') and bool((cfg.get('work-review') or {}).get('tracker'))


def occurrence_name(cadence, d):
    d = day(d)
    if cadence == 'weekly':
        return f'Week of {(d - timedelta(days=d.weekday())).isoformat()}'
    return d.isoformat()


def occ_date(title):
    m = OCC.match(title.strip())
    return day(m[1]) if m else None


def cadence_dir(root, key):
    return Path(root) / 'Work' / 'Cadence' / key


# ---------- documents ----------

def load_doc(root, fw, dump):
    _, shared_doc = modules(fw)
    if not dump:
        return {'kind': 'empty', 'sections': []}
    return shared_doc.load(dump, root)


def children(doc, sec):
    """Direct child sections of sec."""
    secs = doc['sections']
    i = secs.index(sec)
    out = []
    for s in secs[i + 1:]:
        if s['level'] <= sec['level']:
            break
        if s['path'].rsplit(' > ', 1)[0] == sec['path']:
            out.append(s)
    return out


def occurrences(doc, tpl, parent=None):
    """Occurrence sections in document order, under the year section `parent` or at the top."""
    if parent is not None:
        return [s for s in children(doc, parent) if occ_date(s['title'])]
    top = min((s['level'] for s in doc['sections']), default=1)
    return [s for s in doc['sections'] if s['level'] == top and occ_date(s['title'])]


def year_sections(doc):
    top = min((s['level'] for s in doc['sections']), default=1)
    return [s for s in doc['sections'] if s['level'] == top and YEAR.match(s['title'].strip())]


def sub(doc, occ, title):
    return next((s for s in children(doc, occ) if s['title'].strip().lower() == title.lower()), None)


def items_of(sec):
    return [(t.strip(), b) for t, b in (sec or {}).get('items', []) if t.strip()]


def goal_fields(text):
    m = GOAL.match(CARRIED.sub('', text).strip())
    if not m:
        return None
    fields = {}
    for part in (m[3] or '').split(';'):
        k, _, v = part.partition(':')
        if k.strip():
            fields[k.strip().lower()] = v.strip()
    return {'id': m[1], 'text': m[2].strip(), **fields}


def carry_line(text, from_date):
    first = CARRIED.search(text)
    base = CARRIED.sub('', text).strip()
    return f'{base} (carried from {first[1] if first else from_date})'


def carried_items(doc, prev, tpl):
    out = {}
    if not prev:
        return out
    d = occ_date(prev['title']).isoformat()
    for src, (dst, mode) in tpl['carry'].items():
        for text, _ in items_of(sub(doc, prev, src)):
            if mode == 'goals':
                g = goal_fields(text)
                if g and g.get('status', '').lower() in ('done', 'dropped', 'closed'):
                    continue
                if not g and DONE.match(text):
                    continue
            elif DONE.match(text):
                continue
            out.setdefault(dst, []).append(carry_line(text, d))
    return out


# ---------- plan ----------

def runs_path(root, key):
    return cadence_dir(root, key) / 'runs.json'


def last_runs(root, key):
    data = store.read_json(runs_path(root, key), default={}) or {}
    last = {}
    for r in data.get('runs') or []:
        if r['kind'] not in last or r['occurrence'] >= last[r['kind']]['occurrence']:
            last[r['kind']] = r
    return last


def cmd_plan(root, fw, args):
    library, _ = modules(fw)
    cfg = settings(root, fw)
    lcfg = library.settings(root, fw)
    events = load_json_file(option(args, '--calendar'))
    if not isinstance(events, list):
        raise VaultError('--calendar must hold a JSON list of events')
    base = day(option(args, '--date') or date.today().isoformat())
    if '--next-week' in args:
        monday = base - timedelta(days=base.weekday()) + timedelta(days=7)
        days = {monday + timedelta(days=i) for i in range(7)}
    else:
        days = {base}
    only = option(args, '--series')
    idx = library.index_data(root)
    people = library.People(root, fw, lcfg)
    ctxs = library.contexts(root, fw)
    rhythm = cfg['rhythm']
    subs = {}
    for gkey, entry in (cfg.get('series') or {}).items():
        for sm in entry.get('sub-meetings') or []:
            subs[sm['series']] = (gkey, sm)
    meetings, skipped = [], []
    for ev in events:
        if not ev.get('start') or day(ev['start']) not in days:
            continue
        m = library.match_one(ev, lcfg, {'meetings': idx.get('meetings') or [], 'rejected': idx.get('rejected') or []}, people, ctxs)
        key = m.get('series')
        group = subs.get(key)
        ckey = group[0] if group else key
        entry = (cfg.get('series') or {}).get(ckey)
        lib = library.series_map(lcfg).get(ckey) or {}
        if not key or entry is None or lib.get('type') not in TYPES or entry.get('status') == 'closed':
            skipped.append({'title': ev.get('title'), 'start': ev.get('start'), 'reason': m.get('reason') if not key else 'no prep for this series'})
            continue
        if only and only not in (key, ckey):
            continue
        start = when(ev['start'])
        end = when(ev['end']) if ev.get('end') else start + timedelta(minutes=30)
        held = [r for r in idx.get('meetings') or [] if r.get('series') == key and r.get('status') in ('summarized', 'needs-summary')
                and str(r.get('start')) < str(ev['start'])]
        held.sort(key=lambda r: str(r['start']))
        floor = start.date() - timedelta(weeks=rhythm['lookback-weeks'])
        last_held = day(held[-1]['start']) if held and day(held[-1]['start']) >= floor else None
        frm = last_held or floor
        if entry.get('min-window-days'):
            frm = min(frm, start.date() - timedelta(days=entry['min-window-days']))
        runs = last_runs(root, ckey)
        wrapped = None if not last_held else bool(runs.get('wrap') and day(runs['wrap']['occurrence']) >= last_held)
        item = {'series': ckey, 'name': lib.get('name'), 'type': lib.get('type'), 'title': ev.get('title'),
                'start': ev['start'], 'end': end.isoformat(), 'event-id': ev.get('event-id'), 'confidence': m['confidence'],
                'occurrence': occurrence_name(entry.get('cadence', 'weekly'), start.date()),
                'window': {'from': frm.isoformat(), 'last-held': last_held.isoformat() if last_held else None},
                'last-wrapped': wrapped, 'triggers': {}}
        if group:
            item['sub-meeting'] = {'name': group[1]['name'], 'focus': group[1]['focus'], 'series': key}
            chain_from = min(frm, start.date() - timedelta(days=14))
            item['chain'] = [r['meeting'] for r in idx.get('meetings') or []
                             if r.get('series') in {s['series'] for s in entry.get('sub-meetings') or []} | {ckey}
                             and chain_from.isoformat() <= str(r.get('start'))[:10] < start.date().isoformat()
                             and r.get('status') != 'rejected']
        if rhythm['check-minutes']:
            item['triggers']['check'] = (start - timedelta(minutes=rhythm['check-minutes'])).isoformat()
        if rhythm['wrap-minutes']:
            item['triggers']['wrap'] = (end + timedelta(minutes=rhythm['wrap-minutes'])).isoformat()
        meetings.append(item)
    meetings.sort(key=lambda x: x['start'])
    return {'days': sorted(d.isoformat() for d in days), 'meetings': meetings, 'skipped': skipped,
            'morning-prep': rhythm['morning-prep'], 'end-of-day': rhythm['end-of-day']}


# ---------- occurrence ----------

def outline(name, sections, carried):
    lines = [f'# {name}', '']
    for s in sections:
        lines += [f'## {s}', '']
        for x in carried.get(s, []):
            lines.append(f'- {x}')
        if carried.get(s):
            lines.append('')
    return lines


def place(doc, occs, d, container_into=None, after=None, end_before=None):
    earlier = [s for s in occs if occ_date(s['title']) < d]
    if earlier:
        return {'mode': 'before', 'path': earlier[0]['path']}
    if occs:
        return {'mode': 'after', 'path': occs[-1]['path']}
    if after:
        return {'mode': 'after', 'path': after['path']}
    if container_into:
        return {'mode': 'into', 'path': container_into['path']}
    if end_before:
        return {'mode': 'before', 'path': end_before['path']}
    return {'mode': 'end', 'path': None}


def cmd_occurrence(root, fw, key, d, dump, out):
    cfg, lib, entry = series_of(root, fw, key)
    tname, tpl = template_of(lib, entry)
    if not tpl:
        raise VaultError(f'series {key} keeps no record (standing groups stay in chat)')
    if (entry.get('record') or {}).get('owner') == 'other':
        raise VaultError(f'series {key} uses the other person\'s document: write only through its section map')
    d = day(d)
    name = occurrence_name(entry.get('cadence', 'weekly'), d)
    doc = load_doc(root, fw, dump)
    guide = next((s for s in doc['sections'] if s['title'].strip().lower() == 'agent guide'), None)
    sections = list(tpl['sections']) + (['Work review'] if work_review_on(lib, entry, cfg) else [])
    owned = [s for s in tpl['owned'] if s in sections]
    if tpl['year']:
        y = str(d.year)
        years = year_sections(doc)
        ysec = next((s for s in years if s['title'].strip() == y), None)
        if not ysec:
            newer_first = [s for s in years if s['title'].strip() < y]
            yplace = ({'mode': 'before', 'path': newer_first[0]['path']} if newer_first else
                      {'mode': 'after', 'path': years[-1]['path']} if years else
                      {'mode': 'before', 'path': guide['path']} if guide else {'mode': 'end', 'path': None})
            lines = [f'# {y}', '', '## Goal tracker', '']
            return {'series': key, 'step': 'year', 'name': y, 'outline': lines, 'outline-file': write_out(out, lines),
                    'place': yplace, 'allowed': [y], 'then': 'insert it, read the document again and run occurrence again'}
        occs = occurrences(doc, tpl, ysec)
        parent = ysec['path']
        tracker = sub(doc, ysec, 'Goal tracker')
        where = place(doc, occs, d, container_into=ysec, after=tracker)
        prev_all = [s for y_ in years for s in occurrences(doc, tpl, y_)]
    else:
        occs = occurrences(doc, tpl)
        parent = ''
        where = place(doc, occs, d, end_before=guide)
        prev_all = occs
    path = (parent + ' > ' if parent else '') + name
    allowed = [parent] if parent else [name]
    write_paths = [f'{path} > {s}' for s in owned]
    if any(s['path'] == path for s in doc['sections']):
        return {'series': key, 'step': 'exists', 'name': name, 'path': path, 'allowed': write_paths}
    earlier = sorted((s for s in prev_all if occ_date(s['title']) < d), key=lambda s: occ_date(s['title']))
    prev = earlier[-1] if earlier else None
    carried = carried_items(doc, prev, tpl)
    lines = outline(name, sections, carried)
    return {'series': key, 'step': 'occurrence', 'template': tname, 'name': name, 'path': path,
            'previous': prev['path'] if prev else None, 'carried': carried, 'outline': lines,
            'outline-file': write_out(out, lines), 'place': where, 'allowed': allowed, 'write-allowed': write_paths}


# ---------- carry (topic check) ----------

def find_occ(doc, d, tpl):
    for s in doc['sections']:
        od = occ_date(s['title'])
        if od == d:
            return s
    return None


def cmd_carry(root, fw, args):
    key = option(args, '--series')
    cfg, lib, entry = series_of(root, fw, key)
    _, tpl = template_of(lib, entry)
    if not tpl or not tpl['topics']:
        raise VaultError(f'series {key} has no topic sections to carry')
    d = day(option(args, '--date'))
    doc = load_doc(root, fw, option(args, '--dump'))
    occ = find_occ(doc, d, tpl)
    if not occ:
        raise VaultError(f'no occurrence for {d} in the document')
    topics, n = [], 0
    for sec in tpl['topics']:
        for text, _ in items_of(sub(doc, occ, sec)):
            if DONE.match(text):
                continue
            n += 1
            topics.append({'n': n, 'section': sec, 'text': text})
    out = {'series': key, 'occurrence': occ['path'], 'topics': topics}
    nxt = option(args, '--next')
    if not (option(args, '--decisions') or '--missed' in args):
        return out
    if not nxt:
        raise VaultError('--next <date> is needed with --decisions or --missed')
    if '--missed' in args:
        decisions = [{'n': t['n'], 'outcome': 'not'} for t in topics]
    else:
        decisions = load_json_file(option(args, '--decisions'))
    by_n = {t['n']: t for t in topics}
    target_name = occurrence_name(entry.get('cadence', 'weekly'), day(nxt))
    target = next((s for s in doc['sections'] if s['title'].strip() == target_name), None)
    mine = sub(doc, target, 'My topics') if target else None
    existing = [t for t, _ in items_of(mine)]
    new = []
    for dcs in decisions:
        t = by_n.get(dcs.get('n'))
        if not t:
            raise VaultError(f'no topic number {dcs.get("n")}')
        outcome = dcs.get('outcome')
        if outcome == 'covered':
            continue
        if outcome == 'partly':
            if not str(dcs.get('text') or '').strip():
                raise VaultError(f'topic {t["n"]} is partly covered: give the reworded follow-up as text')
            line = f'{CARRIED.sub("", dcs["text"]).strip()} (follow-up from {d.isoformat()})'
        elif outcome == 'not':
            line = carry_line(t['text'], d.isoformat())
        else:
            raise VaultError(f'topic {t["n"]}: outcome must be covered, partly or not')
        if t['section'] != 'My topics' and '(from their topics)' not in line:
            line += ' (from their topics)'
        if CARRIED.sub('', line).strip() not in {CARRIED.sub('', e).strip() for e in existing}:
            new.append(line)
    lines = [f'- {x}' for x in existing + new]
    out.update({'next': target_name, 'section': f'{target["path"]} > My topics' if target else None,
                'needs-occurrence': target is None, 'added': new, 'content': lines,
                'content-file': write_out(option(args, '--out'), lines)})
    return out


# ---------- goals ----------

def cmd_goals(root, fw, key, dump, year, out):
    _, lib, entry = series_of(root, fw, key)
    _, tpl = template_of(lib, entry)
    if not tpl or not tpl['year']:
        raise VaultError(f'series {key} has no goal tracker (1:1 records only)')
    doc = load_doc(root, fw, dump)
    years = year_sections(doc)
    if not years:
        raise VaultError('no year section in the document')
    ysec = next((s for s in years if s['title'].strip() == str(year)), None) if year else years[0]
    if not ysec:
        raise VaultError(f'no {year} section in the document')
    occs = sorted(occurrences(doc, tpl, ysec), key=lambda s: occ_date(s['title']))
    goals = {}
    for occ in occs:
        od = occ_date(occ['title']).isoformat()
        for text, _ in items_of(sub(doc, occ, 'Goals')):
            g = goal_fields(text)
            if not g:
                continue
            row = goals.setdefault(g['id'], {'id': g['id'], 'set': od})
            row.update(text=g['text'], last=od, occurrence=occ['path'])
            for k in ('status', 'target'):
                if g.get(k):
                    row[k] = g[k]
            if row.get('status', '').lower() in ('done', 'dropped', 'closed'):
                row.setdefault('closed', od)
            else:
                row.pop('closed', None)
    rows = sorted(goals.values(), key=lambda r: r['id'])
    lines = []
    for r in rows:
        parts = [r['id'], r['text'], f'set {r["set"]}']
        if r.get('target'):
            parts.append(f'target {r["target"]}')
        parts += [r.get('status', 'no status'), f'last discussed {r["last"]}']
        if r.get('closed'):
            parts.append(f'closed {r["closed"]}')
        lines.append('- ' + ' · '.join(parts))
    return {'series': key, 'section': f'{ysec["path"]} > Goal tracker', 'goals': rows, 'content': lines,
            'content-file': write_out(out, lines)}


# ---------- section map ----------

def normal(path):
    segs = []
    for s in path.split(' > '):
        s = s.strip()
        if YEAR.match(s):
            s = '<year>'
        elif OCC.match(s):
            s = '<occurrence>'
        segs.append(s)
    return ' > '.join(segs)


def map_path(root, key):
    return cadence_dir(root, key) / 'section-map.json'


def cmd_section_map(root, fw, action, key, dump, mapfile):
    series_of(root, fw, key)
    doc = load_doc(root, fw, dump)
    paths = sorted({normal(s['path']) for s in doc['sections']})
    if action == 'propose':
        library, _ = modules(fw)
        people = library.People(root, fw, library.settings(root, fw))
        me = people.user_page()
        hints = ['my ', 'answer', 'response', 'update from'] + ([me.split()[0].lower()] if me else [])
        return {'series': key, 'sections': [{'path': p, 'owner': 'user' if any(h in (' ' + p.lower().split(' > ')[-1] + ' ')
                                                                                for h in hints) else 'other'} for p in paths],
                'next': 'confirm or correct each owner with the user, save it as {"paths": {path: owner}} and run section-map save'}
    if action == 'save':
        m = load_json_file(mapfile)
        owners = (m or {}).get('paths') if isinstance(m, dict) else None
        if not isinstance(owners, dict) or any(v not in ('user', 'other') for v in owners.values()):
            raise VaultError('the map must be {"paths": {"<section path>": "user" | "other"}}')
        owners = {normal(k): v for k, v in owners.items()}
        missing = [p for p in paths if p not in owners]
        if missing:
            raise VaultError(f'the map leaves out sections of the document: {missing[:3]}')
        data = {'paths': owners, 'fingerprint': hashlib.sha256('\n'.join(paths).encode()).hexdigest()[:16],
                'saved': date.today().isoformat()}
        store.write_json(map_path(root, key), data)
        return {'series': key, 'saved': True, 'user-sections': sorted(p for p, v in owners.items() if v == 'user')}
    data = store.read_json(map_path(root, key), default=None)
    if not data:
        raise VaultError(f'no section map for {key}: run section-map propose, confirm it with the user, then save')
    unknown = [p for p in paths if p not in data['paths']]
    if unknown:
        return {'series': key, 'status': 'changed', 'unknown': unknown,
                'next': 'the document no longer matches its section map: stop and ask the user, then save a new map'}, 1
    occs = [s for s in doc['sections'] if occ_date(s['title'])]
    newest = max(occs, key=lambda s: occ_date(s['title'])) if occs else None
    allowed = [s['path'] for s in doc['sections'] if data['paths'].get(normal(s['path'])) == 'user']
    return {'series': key, 'status': 'matches', 'allowed': allowed, 'newest-occurrence': newest['path'] if newest else None}, 0


# ---------- work review ----------

def priority_levels(cfg):
    pm = cfg.get('priority-mapping') or {}
    if pm.get('preset') == 'custom' and pm.get('levels'):
        return [(lv['code'], [x.lower() for x in lv.get('names') or [lv['code']]], bool(lv.get('on-hold'))) for lv in pm['levels']]
    return PRESETS[pm.get('preset') or 'p0-p6']


def cmd_work_review(root, fw, key, items_file, since, out):
    cfg, lib, entry = series_of(root, fw, key)
    items = load_json_file(items_file)
    if not isinstance(items, list):
        raise VaultError('--items must hold a JSON list of tracker items')
    levels = priority_levels(cfg)
    stale = cfg['work-review']['stale-days']
    since_d = day(since) if since else None
    groups = {'in-progress': [], 'todo': [], 'done': []}
    flags = {'blocked': 0, 'stale': 0, 'done-since': 0}
    rank = {code: i for i, (code, _, _) in enumerate(levels)}
    for it in items:
        cat = it.get('status-category') or 'todo'
        if cat not in groups:
            raise VaultError(f'status-category must be todo, in-progress or done, not {cat}')
        pname = str(it.get('priority') or '').lower()
        code, hold = next(((c, h) for c, names, h in levels if pname in names), ('?', False))
        f = []
        if it.get('blocked'):
            f.append('blocked')
        days_in = it.get('days-in-status')
        if cat != 'done' and not hold and isinstance(days_in, int) and days_in >= stale:
            f.append('stale')
        if cat == 'done':
            if not since_d or not it.get('resolved') or day(it['resolved']) < since_d:
                continue
            f.append('done since last time')
        for x in f:
            flags['done-since' if x.startswith('done') else x] += 1
        text = f'[{code}] {it.get("key", "")} {it.get("title", "")}'.strip()
        detail = str(it.get('status') or cat) + (f', {days_in}d' if isinstance(days_in, int) and cat != 'done' else '')
        line = f'{text} — {detail}' + ''.join(f' · {x}' for x in f) + (f' · {it["url"]}' if it.get('url') else '')
        groups[cat].append((rank.get(code, 99), line))
    lines = []
    for cat, title in (('in-progress', 'In progress'), ('todo', 'To do'), ('done', 'Done since last time')):
        if groups[cat]:
            lines.append(f'{title}:')
            lines += [f'- {ln}' for _, ln in sorted(groups[cat], key=lambda x: x[0])]
    return {'series': key, 'content': lines, 'flags': flags, 'content-file': write_out(out, lines)}


# ---------- briefings, runs ----------

def briefing_path(root, key, d):
    return Path(root) / 'Work' / 'Briefings' / day(d).isoformat() / f'{key}.md'


def cmd_briefing(root, fw, action, key, d, file):
    _, lib, _ = series_of(root, fw, key)
    p = briefing_path(root, key, d)
    if action == 'show':
        return {'series': key, 'path': p.relative_to(root).as_posix(), 'exists': p.is_file(),
                'text': p.read_text(encoding='utf-8') if p.is_file() else None}
    body = Path(file or '').read_text(encoding='utf-8') if file and Path(file).is_file() else None
    if body is None:
        raise VaultError('briefing save needs --file <file>')
    refreshed = 0
    if p.is_file():
        m = re.search(r'^refreshed: (\d+)$', p.read_text(encoding='utf-8'), re.M)
        refreshed = int(m[1]) + 1 if m else 1
    head = ['---', 'type: briefing', f'series: {key}', f'date: {day(d).isoformat()}', 'visibility: private',
            f'updated: {datetime.now().isoformat(timespec="minutes")}', f'refreshed: {refreshed}', '---', '',
            f'# Briefing: {lib.get("name") or key} {day(d).isoformat()}', '']
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(head) + body.rstrip('\n') + '\n', encoding='utf-8', newline='\n')
    return {'series': key, 'path': p.relative_to(root).as_posix(), 'refreshed': refreshed}


def cmd_run(root, fw, action, args):
    key = option(args, '--series')
    series_of(root, fw, key)
    if action == 'last':
        last = last_runs(root, key)
        prep, wrap = last.get('prep'), last.get('wrap')
        return {'series': key, 'last': last,
                'unwrapped': bool(prep and (not wrap or wrap['occurrence'] < prep['occurrence']))}
    kind = option(args, '--kind')
    if kind not in ('prep', 'check', 'wrap'):
        raise VaultError('--kind must be prep, check or wrap')
    occ = day(option(args, '--occurrence')).isoformat()
    rec = {'kind': kind, 'occurrence': occ, 'at': datetime.now().isoformat(timespec='seconds')}
    if option(args, '--note'):
        rec['note'] = option(args, '--note')
    if option(args, '--meetings'):
        rec['meetings'] = [m for m in option(args, '--meetings').split(',') if m]

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.setdefault('runs', []).append(rec)
        return data
    store.update_json(runs_path(root, key), apply, default={})
    return {'series': key, 'recorded': rec}


# ---------- ceremony topics ----------

def topics_path(root, key):
    return cadence_dir(root, key) / 'topics.json'


def topic_view(t, today):
    raised = [e['date'] for e in t['history'] if e['kind'] == 'raised']
    first = min(raised) if raised else t['history'][0]['date']
    return dict(t, **{'first-raised': first, 'times-raised': len(raised), 'age-days': (today - day(first)).days,
                      'open-actions': sum(1 for a in t.get('actions') or [] if a['status'] == 'open')})


def cmd_topics(root, fw, action, args):
    key = option(args, '--series')
    _, lib, _ = series_of(root, fw, key)
    if lib.get('type') != 'ceremony':
        raise VaultError(f'series {key} is not a team ceremony; topic trackers belong to ceremonies')
    today = date.today()
    path = topics_path(root, key)
    if action == 'list':
        data = store.read_json(path, default={}) or {}
        want = option(args, '--status')
        rows = [topic_view(t, today) for t in data.get('topics') or [] if not want or t['status'] == want]
        rows.sort(key=lambda r: (-r['times-raised'], r['first-raised']))
        return {'series': key, 'topics': rows}
    tid = option(args, '--id')
    stamp = day(option(args, '--date') or today.isoformat()).isoformat()
    result = {}

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.setdefault('topics', [])
        data.setdefault('next-id', 1)
        if action == 'add':
            t = load_json_file(option(args, '--file'))
            if not isinstance(t, dict) or not str(t.get('title') or '').strip():
                raise VaultError('a topic needs a title')
            vis = t.get('source-visibility') or 'private'
            level, _ = visibility.parse(vis)
            if level == 'contained':
                raise VaultError('material from a standing group never feeds a ceremony')
            if level in ('private', 'shared') and not str(t.get('raise-as') or '').strip():
                raise VaultError('a topic from a private or 1:1 source needs raise-as wording that points to no one')
            new = {'id': f'T{data["next-id"]:03d}', 'title': t['title'].strip(), 'detail': t.get('detail', ''),
                   'column': t.get('column'), 'people': t.get('people') or [], 'links': t.get('links') or [],
                   'source': t.get('source'), 'source-visibility': vis, 'raise-as': t.get('raise-as'),
                   'status': 'open', 'actions': [], 'history': [{'date': stamp, 'kind': 'raised', 'note': t.get('note', '')}]}
            data['next-id'] += 1
            data['topics'].append(new)
            result['topic'] = new
            return data
        t = next((x for x in data['topics'] if x['id'] == tid), None)
        if not t:
            raise VaultError(f'no topic {tid}')
        if action == 'event':
            kind = option(args, '--kind')
            if kind not in TOPIC_EVENTS:
                raise VaultError(f'--kind must be one of {", ".join(TOPIC_EVENTS)}')
            t['history'].append({'date': stamp, 'kind': kind, 'note': option(args, '--note') or ''})
            if kind == 'deferred' or (kind == 'raised' and t['status'] in ('done', 'dropped', 'looks-done')):
                t['status'] = 'open'
            if kind == 'discussed':
                t['status'] = 'actions' if any(a['status'] == 'open' for a in t['actions']) else t['status']
        elif action == 'action':
            if not option(args, '--owner') or not option(args, '--text'):
                raise VaultError('an action needs --owner and --text')
            a = {'n': len(t['actions']) + 1, 'owner': option(args, '--owner'), 'text': option(args, '--text'),
                 'due': day(option(args, '--due')).isoformat() if option(args, '--due') else None, 'status': 'open', 'added': stamp}
            t['actions'].append(a)
            t['status'] = 'actions'
        elif action == 'action-set':
            n = option(args, '--n')
            a = next((x for x in t['actions'] if str(x['n']) == str(n)), None)
            if not a:
                raise VaultError(f'topic {tid} has no action {n}')
            st = option(args, '--status')
            if st not in ('open', 'done', 'dropped'):
                raise VaultError('--status must be open, done or dropped')
            a['status'] = st
            t['history'].append({'date': stamp, 'kind': 'followed-up', 'note': f'action {n} {st}'})
            if t['status'] == 'actions' and not any(x['status'] == 'open' for x in t['actions']):
                t['status'] = 'looks-done'
        elif action == 'status':
            to = option(args, '--to')
            if to not in TOPIC_STATUS:
                raise VaultError(f'--to must be one of {", ".join(TOPIC_STATUS)}')
            t['status'] = to
            t['history'].append({'date': stamp, 'kind': 'note', 'note': f'status {to}'})
        result['topic'] = t
        return data
    if action not in ('add', 'event', 'action', 'action-set', 'status'):
        raise VaultError('topics needs add, event, action, action-set, status or list')
    store.update_json(path, apply, default={})
    return {'series': key, **result}


# ---------- project close ----------

def cmd_project_close(root, fw, key):
    cfg, lib, entry = series_of(root, fw, key)
    if lib.get('type') != 'project':
        raise VaultError(f'series {key} is not a project meeting')
    project = entry.get('project') or key
    held = sorted(k for k, e in (cfg.get('series') or {}).items() if (e.get('project') or k) == project and e.get('status') != 'closed')
    end = entry.get('end')
    return {'project': project, 'series-to-close': held, 'link': entry.get('link'), 'end': end,
            'end-passed': bool(end and day(end) < date.today()),
            'page': f'Work/Cadence/{project}/project.md',
            'summary-sections': ['Outcomes', 'Decisions', 'Handed off (item, to whom)', 'Threads closed or parked'],
            'steps': ['ask: extend the end date or close', 'draft the final summary from the project page and the library',
                      'close or park its threads (Follow-up Tracker, when enabled)', 'close each series (meeting-series close)',
                      'offer to close the linked card or item']}


# ---------- wrap review ----------

def review_path(root):
    return Path(root) / 'Work' / 'Cadence' / 'wrap-review.json'


def review_ids(s):
    out = []
    for x in (s or '').split(','):
        x = x.strip().upper().lstrip('R')
        if x:
            if not x.isdigit():
                raise VaultError(f'not a proposal number: {x}')
            out.append(f'R{int(x):03d}')
    return out


def later_held(root, fw, e):
    """How many of the series' meetings happened after the proposal's meeting (from the library index)."""
    library, _ = modules(fw)
    idx = library.index_data(root)
    return sum(1 for r in idx.get('meetings') or [] if r.get('series') == e.get('series')
               and r.get('status') in ('summarized', 'needs-summary') and str(r.get('start'))[:10] > str(e.get('date')))


def review_render(root, fw, data, cfg):
    lines = ['---', 'type: wrap-review', 'visibility: private', '---', '', '# Wrap Review', '',
             'Proposals from meeting wraps, waiting for you. Written by `cadence.py review`; do not edit. Private: for you only.',
             '', 'Answer in any chat, e.g. "approve 1, 3; dismiss 2". Approved items are applied, then marked done.', '']
    pending = [e for e in data.get('entries') or [] if e['status'] in ('pending', 'approved')]
    by_meeting = {}
    for e in pending:
        by_meeting.setdefault((e.get('date') or '', e.get('citation') or e.get('series') or ''), []).append(e)
    for (d, cit), rows in sorted(by_meeting.items(), reverse=True):
        lines += ['', f'## {cit}', '']
        for e in rows:
            flags = []
            if e['status'] == 'approved':
                flags.append('approved, to apply')
            if e.get('stale'):
                flags.append('stale')
            if e.get('propose-cleanup'):
                flags.append('still stale after several reviews: dismiss or archive?')
            ch = e.get('change') or {}
            lines.append(f'{int(e["id"][1:])}. **{e["kind"]}**' + (f' ({", ".join(flags)})' if flags else '')
                         + f': {ch.get("text", "")}' + (f' → {ch["target"]}' if ch.get('target') else ''))
            lines.append(f'   - Why: {e.get("why", "")}' + (f' ({e["visibility"]})' if e.get('visibility') else ''))
            lines.append(f'   - Proposed {e["proposed"]}')
    if not pending:
        lines.append('Nothing waiting.')
    cleared = [e for e in data.get('entries') or [] if e['status'] in ('auto-cleared', 'done', 'dismissed')]
    if cleared:
        lines += ['', '## Decided or cleared (until cleared from chat)', '']
        for e in cleared:
            why = f': {e["reason"]}' if e.get('reason') else ''
            lines.append(f'- {int(e["id"][1:])}. {e["kind"]}: {(e.get("change") or {}).get("text", "")} — {e["status"]}{why}')
    p = Path(root) / 'Work' / 'Cadence' / 'Wrap Review.md'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def cmd_review(root, fw, action, args):
    cfg = settings(root, fw)
    if action == 'list':
        data = store.read_json(review_path(root), default={}) or {}
        rows = [e for e in data.get('entries') or [] if '--all' in args or e['status'] in ('pending', 'approved')]
        return {'entries': rows, 'pending': sum(1 for e in rows if e['status'] == 'pending'),
                'file': 'Work/Cadence/Wrap Review.md', 'auto-add-tracker-items': cfg['wrap']['auto-add-tracker-items']}
    result = {}
    stamp = date.today().isoformat()

    def apply(data):
        data = data if isinstance(data, dict) else {}
        entries = data.setdefault('entries', [])
        data.setdefault('next-id', 1)
        by_id = {e['id']: e for e in entries}

        def pick(ids, states):
            out = []
            for i in ids:
                e = by_id.get(i)
                if not e:
                    raise VaultError(f'no proposal {int(i[1:])}')
                if e['status'] not in states:
                    raise VaultError(f'proposal {int(i[1:])} is {e["status"]}')
                out.append(e)
            return out
        if action == 'add':
            new = load_json_file(option(args, '--file'))
            new = [new] if isinstance(new, dict) else new
            added, skipped = [], []
            for n in new:
                if n.get('kind') not in REVIEW_KINDS:
                    raise VaultError(f'kind must be one of {", ".join(REVIEW_KINDS)}')
                ch = n.get('change') or {}
                if not str(ch.get('text') or '').strip() or not str(n.get('why') or '').strip():
                    raise VaultError('each proposal needs change.text and why (the evidence, cited)')
                if n.get('visibility'):
                    visibility.parse(n['visibility'])
                key = n.get('key') or f'{n["kind"]}|{ch.get("target", "")}|{ch["text"].strip().lower()}'
                if any(e.get('key') == key and e['status'] in ('pending', 'approved') for e in entries):
                    skipped.append(key)
                    continue
                e = {'id': f'R{data["next-id"]:03d}', 'key': key, 'kind': n['kind'], 'series': n.get('series'),
                     'meeting': n.get('meeting'), 'citation': n.get('citation'), 'date': day(n['date']).isoformat() if n.get('date') else stamp,
                     'change': ch, 'why': n['why'], 'visibility': n.get('visibility'), 'status': 'pending',
                     'proposed': stamp, 'stale-seen': 0}
                data['next-id'] += 1
                entries.append(e)
                added.append(e['id'])
            result.update(added=added, skipped=skipped)
        elif action == 'decide':
            appr = pick(review_ids(option(args, '--approve')), ('pending',))
            dism = pick(review_ids(option(args, '--dismiss')), ('pending', 'approved'))
            done = pick(review_ids(option(args, '--done')), ('approved', 'pending'))
            for e in appr:
                e.update(status='approved', decided=stamp)
            for e in dism:
                e.update(status='dismissed', decided=stamp)
            for e in done:
                e.update(status='done', applied=stamp)
            result.update(apply=[e for e in appr], dismissed=[e['id'] for e in dism], done=[e['id'] for e in done],
                          next='apply each approved change through its script, then decide --done with their numbers')
        elif action == 'clean':
            resolved = load_json_file(option(args, '--file')) if option(args, '--file') else []
            for r in resolved:
                e = pick(review_ids(str(r.get('id'))), ('pending', 'approved'))[0]
                if not str(r.get('reason') or '').strip():
                    raise VaultError('each cleared proposal needs a reason')
                e.update(status='auto-cleared', reason=r['reason'], decided=stamp)
            limit = cfg['wrap']['stale-reviews']
            cleanup = []
            for e in entries:
                if e['status'] != 'pending':
                    continue
                e['stale'] = later_held(root, fw, e) >= 2
                if e['stale']:
                    e['stale-seen'] = e.get('stale-seen', 0) + 1
                    e['propose-cleanup'] = e['stale-seen'] >= limit
                    if e['propose-cleanup']:
                        cleanup.append(e['id'])
            result.update({'cleared': [r.get('id') for r in resolved],
                           'stale': [e['id'] for e in entries if e.get('stale') and e['status'] == 'pending'],
                           'propose-cleanup': cleanup})
        elif action == 'clear':
            if '--all' in args and '--yes' not in args:
                raise VaultError('clearing everything needs --yes, on the user\'s say')
            keep = [] if '--all' in args else [e for e in entries if e['status'] in ('pending', 'approved')]
            result['removed'] = len(entries) - len(keep)
            data['entries'] = keep
        elif action == 'archive':
            ids = review_ids(option(args, '--ids'))
            if not ids:
                raise VaultError('archive needs --ids')
            moving = pick(ids, ('pending', 'approved', 'dismissed', 'auto-cleared'))

            def arch(a):
                a = a if isinstance(a, dict) else {}
                a.setdefault('entries', []).extend(dict(e, archived=stamp) for e in moving)
                return a
            store.update_json(review_path(root).with_name('wrap-review-archive.json'), arch, default={})
            data['entries'] = [e for e in entries if e not in moving]
            result['archived'] = ids
        else:
            raise VaultError('review needs add, list, decide, clean, clear or archive')
        return data
    data = store.update_json(review_path(root), apply, default={})
    review_render(root, fw, data, cfg)
    result['pending'] = sum(1 for e in data.get('entries') or [] if e['status'] == 'pending')
    return result


# ---------- check ----------

def cmd_check(root, fw):
    problems, notes = [], []
    try:
        cfg = settings(root, fw)
    except VaultError as e:
        return {'problems': [str(e)], 'notes': []}, 1
    library, _ = modules(fw)
    try:
        lmap = library.series_map(library.settings(root, fw))
    except VaultError as e:
        return {'problems': [str(e)], 'notes': []}, 1
    contacts = {p.stem for p in (Path(root) / 'Contacts').glob('*.md')}
    metric_ids = {m['id'] for m in cfg.get('metrics') or []}
    for key, e in (cfg.get('series') or {}).items():
        lib = lmap.get(key)
        if not lib:
            problems.append(f'{key}: no Meeting Library series with this key')
            continue
        if lib.get('type') not in TYPES:
            problems.append(f'{key}: library type {lib.get("type")} has no prep')
        for p in e.get('people') or []:
            if p['page'] not in contacts:
                problems.append(f'{key}: person {p["page"]} has no contact page')
        for m in e.get('metrics') or []:
            if m not in metric_ids:
                problems.append(f'{key}: metric {m} is not in the shared list')
        for sm in e.get('sub-meetings') or []:
            if sm['series'] not in lmap:
                problems.append(f'{key}: sub-meeting {sm["name"]} points to unknown library series {sm["series"]}')
        rec = e.get('record') or {}
        if lib.get('type') == '1on1-other-leads' and rec.get('owner') == 'other' and rec.get('platform') not in (None, 'none', 'local') \
                and not map_path(root, key).is_file():
            problems.append(f'{key}: the other person\'s document has no saved section map')
        try:
            template_of(lib, e)
        except VaultError as ex:
            problems.append(f'{key}: {ex}')
    for key, lib in lmap.items():
        if lib.get('type') in TYPES and key not in (cfg.get('series') or {}) and lib.get('status') != 'closed':
            notes.append(f'{key}: a {lib["type"]} series with no prep settings (prep uses defaults)')
    return {'problems': problems, 'notes': notes, 'series': len(cfg.get('series') or {})}, 1 if problems else 0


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
    cmds = ('plan', 'occurrence', 'carry', 'goals', 'section-map', 'work-review', 'briefing', 'run', 'topics', 'project',
            'guide', 'check', 'review')
    if not argv or argv[0] not in cmds:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    cmd, args = argv[0], argv[1:]
    if cmd == 'guide':
        lines = GUIDE.split('\n')
        emit({'version': GUIDE_VERSION, 'title': 'Agent guide', 'content': lines,
              'content-file': write_out(option(args, '--out'), lines)})
    try:
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        if cmd == 'plan':
            need(args, '--calendar')
            emit(cmd_plan(root, fw, args))
        if cmd == 'occurrence':
            need(args, '--series', '--date')
            emit(cmd_occurrence(root, fw, option(args, '--series'), option(args, '--date'), option(args, '--dump'), option(args, '--out')))
        if cmd == 'carry':
            need(args, '--series', '--date', '--dump')
            emit(cmd_carry(root, fw, args))
        if cmd == 'goals':
            need(args, '--series', '--dump')
            emit(cmd_goals(root, fw, option(args, '--series'), option(args, '--dump'), option(args, '--year'), option(args, '--out')))
        if cmd == 'section-map':
            if not pos or pos[0] not in ('propose', 'save', 'check'):
                emit({'error': 'section-map needs propose, save or check'}, 2)
            need(args, '--series', '--dump')
            r = cmd_section_map(root, fw, pos[0], option(args, '--series'), option(args, '--dump'), option(args, '--map'))
            emit(*r) if isinstance(r, tuple) else emit(r)
        if cmd == 'work-review':
            need(args, '--series', '--items')
            emit(cmd_work_review(root, fw, option(args, '--series'), option(args, '--items'), option(args, '--since'), option(args, '--out')))
        if cmd == 'briefing':
            if not pos or pos[0] not in ('save', 'show'):
                emit({'error': 'briefing needs save or show'}, 2)
            need(args, '--series', '--date')
            emit(cmd_briefing(root, fw, pos[0], option(args, '--series'), option(args, '--date'), option(args, '--file')))
        if cmd == 'run':
            if not pos or pos[0] not in ('record', 'last'):
                emit({'error': 'run needs record or last'}, 2)
            need(args, '--series')
            emit(cmd_run(root, fw, pos[0], args))
        if cmd == 'topics':
            if not pos:
                emit({'error': 'topics needs add, event, action, action-set, status or list'}, 2)
            need(args, '--series')
            emit(cmd_topics(root, fw, pos[0], args))
        if cmd == 'project':
            if not pos or pos[0] != 'close':
                emit({'error': 'project needs close'}, 2)
            need(args, '--series')
            emit(cmd_project_close(root, fw, option(args, '--series')))
        if cmd == 'check':
            emit(*cmd_check(root, fw))
        if cmd == 'review':
            if not pos:
                emit({'error': 'review needs add, list, decide, clean, clear or archive'}, 2)
            emit(cmd_review(root, fw, pos[0], args))
    except (VaultError, store.LockTimeout) as e:
        emit({'error': str(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
