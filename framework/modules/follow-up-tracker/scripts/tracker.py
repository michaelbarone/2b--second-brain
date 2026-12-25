"""Follow-up Tracker: the private item store, threads, runs and cursors, mention counts and the report.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/follow-up-tracker/scripts/tracker.py <command> --vault <root>

run start | finish [--complete] [--note T] | status    the update run's window; a stopped run is redone over its window
cursor get --source S | set --source S --to T          per-source cursors, set only during a running run
add --file <items.json>          new items written without asking: priority rules applied, duplicates merged into
                                 notes, first-aware moved earlier, visibility combined from the sources. One item or
                                 a list: {"text": T, "type": todo|raise|waiting|aware, "person": P (raise and waiting
                                 need one), "priority": top|high|normal, "due": D, "horizon": today|this-week|
                                 this-month|this-quarter, "thread": ID, "note": T, "source" or "sources": [{"citation":
                                 T or "link": URL, "date": D, "visibility": V}]}
list [--person P] [--thread T] [--type T] [--status S] [--priority P] [--due-soon] [--untouched] [--audience L]
edit <id> --set field=value [--set ...]                text, type, person, priority, horizon, due, thread
note <id> --text T [--date D] [--summary T]   a dated note; --summary also replaces the item's summary
looks-done <id> --evidence T [--link URL]
close <id> --status done|dropped|open --by-user        only the user closes, drops or reopens
report                           the report's sections for the current or last run
threads add --file F ({"title": T, "id": ID?, "summary": T, "visibility": V, "documents": [..], "links": [..]})
        | note --id T --text X | status --id T --to S [--by-user] | list [--state S] | show --id T | suggest
mentions add --file F | recommend                      counts per channel (no message text); watched-source suggestions
promote <id> [--card <page>]     fields for a Projects card from a todo; --card records the link
view                             regenerate Tracker.md and Threads.md
check                            the store, people, threads and the last run (for health)

Store: Work/Tracker/. Settings: _2b/config/follow-up-tracker.json. See modules/follow-up-tracker/module.md.
Any command takes --now D: the date taken as today (tests, catching up).
Output is JSON on stdout. Exit codes: 0 done, 1 error or problems found, 2 usage.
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
import visibility  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'follow-up-tracker'
TYPES = ('todo', 'raise', 'waiting', 'aware')
STATUSES = ('open', 'looks-done', 'done', 'dropped')
LEVELS = ('top', 'high', 'normal')
HORIZONS = ('today', 'this-week', 'this-month', 'this-quarter')
EDITABLE = ('text', 'type', 'person', 'priority', 'horizon', 'due', 'thread')
THREAD_STATES = ('active', 'parked', 'closed')
FLAGS = {'--complete', '--due-soon', '--untouched', '--by-user'}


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


def multi(args, name):
    return [args[i + 1] for i, a in enumerate(args) if a == name and i + 1 < len(args)]


def day(s):
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        raise VaultError(f'not a date: {s}')


TODAY = None  # --now D


def today():
    return TODAY or date.today()


def now():
    return datetime.now().isoformat(timespec='seconds')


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


def tdir(root):
    return Path(root) / 'Work' / 'Tracker'


def path(root, name):
    return tdir(root) / name


def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', re.sub(r'\s+', ' ', str(s or '').lower())).strip()


def base(fw):
    sys.path.insert(0, str(Path(fw) / 'modules' / 'professional-base' / 'scripts'))
    import people  # noqa: E402
    import workhours  # noqa: E402
    return people, workhours


# ---------- people and working days ----------

def relations(root, fw):
    """{page: role} for the user's manager, managers above, and reports, from Professional Base."""
    people, _ = base(fw)
    recs = people.people(root)
    me = next((n for n, r in recs.items() if r['fm'].get('self') in (True, 'true')), None)
    roles = {}
    if not me:
        return roles, set(recs)
    for r in people.as_list(recs[me]['fm'].get('reports')):
        roles[people.link_name(r)] = 'report'
    cur, seen, first = me, set(), True
    while cur and cur not in seen and cur in recs:
        seen.add(cur)
        mgr = people.as_list(recs[cur]['fm'].get('manager'))
        cur = people.link_name(mgr[0]) if mgr else None
        if cur:
            roles.setdefault(cur, 'manager' if first else 'level-above')
            first = False
    return roles, set(recs)


def working_days(root, fw):
    people, workhours = base(fw)
    cfg, _ = people.settings(root, fw)
    org = cfg['organization']
    try:
        days, _, _ = workhours.parse_hours(org.get('working-hours') or 'mon-fri 09:00-17:00')
    except VaultError:
        days = {0, 1, 2, 3, 4}
    hol = set()
    for d in org.get('holidays') or []:
        try:
            hol.add(date.fromisoformat(d))
        except ValueError:
            pass
    return days, hol


def due_soon(due, n, days, hol, start=None):
    """Past due, or due within n working days from start (today)."""
    d0 = start or today()
    if due < d0:
        return True
    cur, count = d0, 0
    while cur < due:
        cur += timedelta(days=1)
        if cur.weekday() in days and cur not in hol:
            count += 1
            if count > n:
                return False
    return True


# ---------- store ----------

def read_items(root):
    return store.read_json(path(root, 'items.json'), default={}) or {}


def find(data, iid):
    it = next((x for x in data.get('items') or [] if x['id'] == str(iid).upper()), None)
    if not it:
        raise VaultError(f'no item {iid}')
    return it


def update_items(root, fn):
    out = store.update_json(path(root, 'items.json'), fn, default={})
    return out


def sets_of(root):
    reg = store.read_json(Path(root) / '_2b' / 'config' / 'sources.json', default={}) or {}
    return {k: set(v.get('sources') or []) for k, v in (reg.get('sets') or {}).items()}


def rule_hit(rule, item, src, roles, sets):
    m = rule.get('match') or {}
    if not m:
        return False
    for k, v in m.items():
        if k == 'source':
            ok = src.get('id') == v or src.get('id') in sets.get(v, set())
        elif k == 'series':
            ok = src.get('series') == v
        elif k == 'series-type':
            ok = src.get('series-type') == v
        elif k == 'person-role':
            ok = roles.get(item.get('person')) == v
        elif k == 'type':
            ok = item.get('type') == v
        elif k == 'due-within-days':
            ok = bool(item.get('due')) and (day(item['due']) - today()).days <= int(v)
        else:
            ok = False
        if not ok:
            return False
    return True


def priority_for(item, cfg, roles, sets):
    if item.get('priority') in LEVELS:
        return item['priority'], 'given'
    srcs = item.get('sources') or []
    for i, rule in enumerate(cfg.get('priority-rules') or []):
        for src in srcs or [{}]:
            if rule_hit(rule, item, src, roles, sets):
                return rule['level'], f'rule {i + 1}'
    watched = {w['source']: w.get('priority', 'normal') for w in cfg.get('watched') or []}
    for src in srcs:
        if src.get('id') in watched:
            return watched[src['id']], f'watched {src["id"]}'
    return 'normal', 'default'


def item_visibility(sources):
    return visibility.combine([s.get('visibility') or 'private' for s in sources])


# ---------- runs and cursors ----------

def read_state(root):
    return store.read_json(path(root, 'state.json'), default={}) or {}


def current_run(state):
    runs = state.get('runs') or []
    return runs[-1] if runs and runs[-1]['status'] == 'running' else None


def cmd_run(root, fw, action, args):
    cfg = settings(root, fw)
    if action == 'status':
        st = read_state(root)
        runs = st.get('runs') or []
        return {'current': current_run(st), 'last': runs[-1] if runs else None,
                'last-complete': next((r for r in reversed(runs) if r['status'] == 'complete'), None)}
    result = {}

    def apply(st):
        st = st if isinstance(st, dict) else {}
        runs = st.setdefault('runs', [])
        st.setdefault('cursors', {})
        cur = current_run(st)
        if action == 'start':
            if cur:
                result.update(run=cur, resumed=True)
                return st
            last_complete = next((r for r in reversed(runs) if r['status'] == 'complete'), None)
            partial = runs[-1] if runs and runs[-1]['status'] == 'partial' else None
            if partial:
                frm, redo = partial['from'], True
            elif last_complete:
                frm, redo = last_complete['start'][:10], False
            else:
                frm, redo = (today() - timedelta(days=cfg['first-run-days'])).isoformat(), False
            run = {'id': len(runs) + 1, 'start': now(), 'from': frm, 'status': 'running', 'first': not runs, 'redo': redo}
            runs.append(run)
            result.update(run=run, resumed=False)
            return st
        if not cur:
            raise VaultError('no run is in progress: run start first')
        cur['status'] = 'complete' if '--complete' in args else 'partial'
        cur['finished'] = now()
        if option(args, '--note'):
            cur['note'] = option(args, '--note')
        result.update(run=cur)
        return st
    store.update_json(path(root, 'state.json'), apply, default={})
    return result


def cmd_cursor(root, action, args):
    src = option(args, '--source')
    if not src:
        raise VaultError('cursor needs --source <id>')
    if action == 'get':
        return {'source': src, 'cursor': (read_state(root).get('cursors') or {}).get(src)}
    to = option(args, '--to')
    if not to:
        raise VaultError('cursor set needs --to <value>')

    def apply(st):
        st = st if isinstance(st, dict) else {}
        if not current_run(st):
            raise VaultError('cursors move only during a running run, after a complete scan of the source')
        st.setdefault('cursors', {})[src] = {'value': to, 'run': current_run(st)['id'], 'set': now()}
        return st
    store.update_json(path(root, 'state.json'), apply, default={})
    return {'source': src, 'cursor': to}


# ---------- add ----------

def check_source(s):
    if not isinstance(s, dict) or not (s.get('citation') or s.get('link')):
        raise VaultError('each item needs a source with a citation or a link')
    if s.get('date'):
        day(s['date'])
    visibility.parse(s.get('visibility') or 'private')


def cmd_add(root, fw, file):
    cfg = settings(root, fw)
    new = load_json_file(file)
    if isinstance(new, dict):
        new = [new]
    if not isinstance(new, list):
        raise VaultError('--file must hold an item or a list of items')
    roles, pages = relations(root, fw)
    sets = sets_of(root)
    run = current_run(read_state(root))
    added, merged, warnings = [], [], []

    def apply(data):
        data = data if isinstance(data, dict) else {}
        items = data.setdefault('items', [])
        data.setdefault('next-id', 1)
        for raw in new:
            t = raw.get('type')
            if t not in TYPES:
                raise VaultError(f'type must be one of {", ".join(TYPES)}: {raw}')
            text = str(raw.get('text') or '').strip()
            if not text:
                raise VaultError('each item needs text')
            person = raw.get('person')
            if t in ('raise', 'waiting') and not person:
                raise VaultError(f'a {t} item needs a person: {text}')
            if person and person not in pages:
                warnings.append(f'{person}: no contact page; kept as written')
            srcs = raw.get('sources') or ([raw['source']] if raw.get('source') else [])
            if not srcs:
                raise VaultError(f'each item needs a source: {text}')
            for s in srcs:
                check_source(s)
            if raw.get('due'):
                day(raw['due'])
            if raw.get('horizon') and raw['horizon'] not in HORIZONS:
                raise VaultError(f'horizon must be one of {", ".join(HORIZONS)}')
            first = min(str(s.get('date') or today().isoformat())[:10] for s in srcs)
            links = {s.get('link') for s in srcs if s.get('link')}
            dup = next((x for x in items if x['status'] in ('open', 'looks-done') and (
                (x['type'] == t and x.get('person') == person and norm(x['text']) == norm(text))
                or links & {s.get('link') for s in x['sources'] if s.get('link')})), None)
            if dup:
                fresh = [s for s in srcs if s not in dup['sources']]
                dup['sources'] += fresh
                if first < dup['first-aware']:
                    dup['first-aware'] = first
                note = raw.get('note') or (f'seen again: {fresh[0].get("citation") or fresh[0].get("link")}' if fresh else '')
                if note:
                    dup['notes'].append({'date': today().isoformat(), 'text': note})
                dup['visibility'] = item_visibility(dup['sources'])
                dup['changed'] = now()
                merged.append(dup['id'])
                continue
            it = {'id': f'F{data["next-id"]:04d}', 'type': t, 'text': text, 'person': person, 'horizon': raw.get('horizon'),
                  'due': raw.get('due'), 'thread': raw.get('thread'), 'links': raw.get('links') or [], 'notes': [],
                  'status': 'open', 'sources': srcs, 'first-aware': first, 'added': today().isoformat(), 'changed': now(),
                  'run': run['id'] if run else None}
            if raw.get('note'):
                it['notes'].append({'date': today().isoformat(), 'text': raw['note']})
            it['priority'], it['priority-from'] = priority_for(dict(it, priority=raw.get('priority')), cfg, roles, sets)
            it['visibility'] = item_visibility(srcs)
            data['next-id'] += 1
            items.append(it)
            added.append(it['id'])
        return data
    update_items(root, apply)
    render(root, fw)
    return {'added': added, 'merged': merged, 'warnings': warnings}


# ---------- list, edit ----------

def view_row(it, cfg, days, hol):
    r = dict(it)
    r['age-days'] = (today() - day(it['first-aware'])).days
    r['untouched-days'] = (today() - day(it['changed'])).days
    r['due-soon'] = bool(it.get('due') and it['status'] in ('open', 'looks-done')
                         and due_soon(day(it['due']), cfg['due-soon-working-days'], days, hol))
    r['past-due'] = bool(it.get('due') and day(it['due']) < today() and it['status'] in ('open', 'looks-done'))
    return r


def cmd_list(root, fw, args):
    cfg = settings(root, fw)
    days, hol = working_days(root, fw)
    want = {k: option(args, f'--{k}') for k in ('person', 'thread', 'type', 'status', 'priority')}
    audience = option(args, '--audience')
    if audience:
        visibility.parse(audience)
    rows, held = [], 0
    for it in read_items(root).get('items') or []:
        if not want['status'] and it['status'] not in ('open', 'looks-done'):
            continue
        if any(v and str(it.get(k) or '') != v for k, v in want.items()):
            continue
        if audience and not visibility.allowed(it.get('visibility'), audience):
            held += 1
            continue
        r = view_row(it, cfg, days, hol)
        if '--due-soon' in args and not r['due-soon']:
            continue
        if '--untouched' in args and r['untouched-days'] < cfg['untouched-days']:
            continue
        rows.append(r)
    rows.sort(key=lambda r: (LEVELS.index(r['priority']), str(r.get('thread') or '~'), TYPES.index(r['type']), r['first-aware']))
    out = {'items': rows}
    if audience:
        out['held-back'] = held
    return out


def change(root, fw, iid, fn):
    result = {}

    def apply(data):
        it = find(data, iid)
        fn(it)
        it['changed'] = now()
        result['item'] = it
        return data
    update_items(root, apply)
    render(root, fw)
    return result


def cmd_edit(root, fw, iid, sets):
    if not sets:
        raise VaultError('edit needs --set field=value')
    _, pages = relations(root, fw)

    def fn(it):
        for s in sets:
            k, _, v = s.partition('=')
            k, v = k.strip(), v.strip() or None
            if k not in EDITABLE:
                raise VaultError(f'{k} can\'t be edited this way (editable: {", ".join(EDITABLE)}; status through close or looks-done)')
            if k == 'type' and v not in TYPES:
                raise VaultError(f'type must be one of {", ".join(TYPES)}')
            if k == 'priority' and v not in LEVELS:
                raise VaultError(f'priority must be one of {", ".join(LEVELS)}')
            if k == 'horizon' and v and v not in HORIZONS:
                raise VaultError(f'horizon must be one of {", ".join(HORIZONS)}')
            if k == 'due' and v:
                day(v)
            if k == 'thread' and v and not any(t['id'] == v for t in read_threads(root).get('threads') or []):
                raise VaultError(f'no thread {v}')
            if k == 'text' and not v:
                raise VaultError('text can\'t be empty')
            old = it.get(k)
            it[k] = v
            if k == 'priority':
                it['priority-from'] = 'user'
            it['notes'].append({'date': today().isoformat(), 'text': f'{k}: {old} -> {v}'})
        if it['type'] in ('raise', 'waiting') and not it.get('person'):
            raise VaultError(f'a {it["type"]} item needs a person')
    return change(root, fw, iid, fn)


def cmd_note(root, fw, iid, text):
    if not text:
        raise VaultError('note needs --text')
    return change(root, fw, iid, lambda it: it['notes'].append({'date': today().isoformat(), 'text': text}))


def cmd_looks_done(root, fw, iid, evidence, link):
    if not evidence:
        raise VaultError('looks-done needs --evidence: what happened, with its source')

    def fn(it):
        if it['status'] != 'open':
            raise VaultError(f'{it["id"]} is {it["status"]}, not open')
        it['status'] = 'looks-done'
        it['evidence'] = {'date': today().isoformat(), 'text': evidence, 'link': link}
    return change(root, fw, iid, fn)


def cmd_close(root, fw, iid, status, by_user):
    if status not in ('done', 'dropped', 'open'):
        raise VaultError('--status must be done, dropped or open')
    if not by_user:
        raise VaultError('only the user closes, drops or reopens an item: pass --by-user when they said so')

    def fn(it):
        it['status'] = status
        if status == 'open':
            it.pop('evidence', None)
        it['notes'].append({'date': today().isoformat(), 'text': f'status: {status} (by the user)'})
        if status in ('done', 'dropped'):
            it['closed'] = today().isoformat()
    out = change(root, fw, iid, fn)
    it = out['item']
    out['offer-close-in-source'] = bool(status == 'done' and settings(root, fw)['reminders'].get('offer-close')
                                        and any(s.get('id') == settings(root, fw)['reminders'].get('source') for s in it['sources']))
    return out


# ---------- report ----------

def cmd_report(root, fw):
    cfg = settings(root, fw)
    days, hol = working_days(root, fw)
    st = read_state(root)
    runs = st.get('runs') or []
    run = runs[-1] if runs else None
    items = [view_row(it, cfg, days, hol) for it in read_items(root).get('items') or []]
    live = [r for r in items if r['status'] in ('open', 'looks-done')]
    new = [r for r in items if run and r.get('run') == run['id']]
    by_type = {t: [r['id'] for r in new if r['type'] == t] for t in TYPES}
    return {'run': run, 'private-note': 'Every change applies to the local, private tracker only.',
            'new': by_type,
            'looks-done': [r for r in live if r['status'] == 'looks-done'],
            'top-high': [r['id'] for r in live if r['status'] == 'open' and r['priority'] in ('top', 'high')],
            'past-due': [r['id'] for r in live if r['past-due']],
            'due-soon': [r['id'] for r in live if r['due-soon'] and not r['past-due']],
            'untouched': [r['id'] for r in live if r['untouched-days'] >= cfg['untouched-days']],
            'cursors': st.get('cursors') or {}, 'open': len(live)}


# ---------- threads ----------

def read_threads(root):
    return store.read_json(path(root, 'threads.json'), default={}) or {}


def cmd_threads(root, fw, action, args):
    if action == 'list':
        want = option(args, '--state')
        rows = [t for t in read_threads(root).get('threads') or [] if not want or t['state'] == want]
        counts = {}
        for it in read_items(root).get('items') or []:
            if it.get('thread') and it['status'] in ('open', 'looks-done'):
                counts[it['thread']] = counts.get(it['thread'], 0) + 1
        return {'threads': [dict(t, **{'open-items': counts.get(t['id'], 0)}) for t in rows]}
    if action == 'show':
        tid = option(args, '--id')
        t = next((x for x in read_threads(root).get('threads') or [] if x['id'] == tid), None)
        if not t:
            raise VaultError(f'no thread {tid}')
        items = [it for it in read_items(root).get('items') or [] if it.get('thread') == tid]
        return {'thread': t, 'items': items}
    if action == 'suggest':
        groups = {}
        for it in read_items(root).get('items') or []:
            if it.get('thread') or it['status'] not in ('open', 'looks-done'):
                continue
            words = {w for w in norm(it['text']).split() if len(w) > 4}
            for w in words:
                groups.setdefault((it.get('person'), w), []).append(it)
        out = []
        for (person, word), its in groups.items():
            runs = {it.get('run') for it in its}
            if len(its) >= 3 and len(runs) >= 2:
                out.append({'person': person, 'word': word, 'items': sorted(it['id'] for it in its)})
        uniq, seen = [], set()
        for s in sorted(out, key=lambda s: -len(s['items'])):
            key = tuple(s['items'])
            if key not in seen:
                seen.add(key)
                uniq.append(s)
        return {'suggestions': uniq}
    result = {}

    def apply(data):
        data = data if isinstance(data, dict) else {}
        threads = data.setdefault('threads', [])
        if action == 'add':
            t = load_json_file(option(args, '--file'))
            if isinstance(t, list):
                raise VaultError('threads add takes one thread (a JSON object), not a list: add each in turn')
            if not isinstance(t, dict) or not str(t.get('title') or '').strip():
                raise VaultError('a thread needs a title')
            vis = t.get('visibility') or 'private'
            visibility.parse(vis)
            prefix = re.sub(r'[^a-z0-9-]', '', str(t.get('prefix') or 'th').lower()) or 'th'
            n = 1 + sum(1 for x in threads if x['id'].startswith(prefix + '-'))
            tid = str(t.get('id') or '').strip() or f'{prefix}-{n}'  # an ID given is kept, so later edits can name it
            if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', tid):
                raise VaultError(f'thread id {tid}: lower-case letters, digits and hyphens only')
            if any(x['id'] == tid for x in threads):
                raise VaultError(f'a thread {tid} already exists')
            new = {'id': tid, 'title': t['title'].strip(), 'summary': t.get('summary', ''), 'state': 'active',
                   'visibility': vis, 'documents': t.get('documents') or [], 'links': t.get('links') or [],
                   'notes': [], 'created': today().isoformat(), 'changed': now()}
            threads.append(new)
            result['thread'] = new
            return data
        tid = option(args, '--id')
        t = next((x for x in threads if x['id'] == tid), None)
        if not t:
            raise VaultError(f'no thread {tid}')
        if action == 'note':
            text = option(args, '--text')
            if not text:
                raise VaultError('note needs --text')
            t['notes'].append({'date': day(option(args, '--date') or today().isoformat()).isoformat(), 'text': text,
                               'source': option(args, '--source')})
            if option(args, '--summary'):
                t['summary'] = option(args, '--summary')
        elif action == 'status':
            to = option(args, '--to')
            if to not in THREAD_STATES:
                raise VaultError(f'--to must be one of {", ".join(THREAD_STATES)}')
            if to == 'closed' and '--by-user' not in args:
                raise VaultError('only the user closes a thread: pass --by-user when they said so')
            t['state'] = to
            t['notes'].append({'date': today().isoformat(), 'text': f'state: {to}'})
        else:
            raise VaultError('threads needs add, note, status, list, show or suggest')
        t['changed'] = now()
        result['thread'] = t
        return data
    store.update_json(path(root, 'threads.json'), apply, default={})
    render(root, fw)
    return result


# ---------- mentions ----------

def cmd_mentions(root, fw, action, args):
    cfg = settings(root, fw)
    if action == 'recommend':
        data = store.read_json(path(root, 'mentions.json'), default={}) or {}
        watched = {w['source'] for w in cfg.get('watched') or []}
        reg = store.read_json(Path(root) / '_2b' / 'config' / 'sources.json', default={}) or {}
        locators = {s.get('locator'): s['id'] for s in reg.get('sources') or [] if s.get('locator')}
        out = []
        for ch, rows in (data.get('channels') or {}).items():
            total, runs = sum(r['n'] for r in rows), len({r['run'] for r in rows})
            if total >= cfg['recommend']['mentions'] and runs >= cfg['recommend']['runs'] and locators.get(ch) not in watched:
                out.append({'channel': ch, 'mentions': total, 'runs': runs, 'registered-as': locators.get(ch)})
        return {'recommend': sorted(out, key=lambda r: -r['mentions'])}
    if action != 'add':
        raise VaultError('mentions needs add or recommend')
    rows = load_json_file(option(args, '--file'))
    run = current_run(read_state(root))
    if not run:
        raise VaultError('mentions are counted during a running run')
    if not isinstance(rows, list) or any(set(r) - {'channel', 'count'} for r in rows):
        raise VaultError('mentions --file is a list of {"channel": <locator>, "count": <n>}; no message text')

    def apply(data):
        data = data if isinstance(data, dict) else {}
        chans = data.setdefault('channels', {})
        for r in rows:
            entries = chans.setdefault(str(r['channel']), [])
            entries[:] = [e for e in entries if e['run'] != run['id']] + [{'run': run['id'], 'n': int(r['count']), 'date': today().isoformat()}]
        return data
    store.update_json(path(root, 'mentions.json'), apply, default={})
    return {'counted': len(rows), 'run': run['id']}


# ---------- promote ----------

def cmd_promote(root, fw, iid, card):
    it = find(read_items(root), iid)
    if it['type'] != 'todo':
        raise VaultError('only a todo becomes a Projects card')
    if card:
        return change(root, fw, iid, lambda x: (x['links'].append(f'[[{card}]]'),
                                               x['notes'].append({'date': today().isoformat(), 'text': f'promoted to [[{card}]]'})))
    return {'card': {'title': it['text'], 'person': it.get('person'), 'due': it.get('due'),
                     'sources': [s.get('citation') or s.get('link') for s in it['sources']], 'visibility': it['visibility']},
            'next': 'create the card through core Projects, then run promote <id> --card <page name>'}


# ---------- views ----------

def render(root, fw):
    cfg = settings(root, fw)
    try:
        days, hol = working_days(root, fw)
    except VaultError:
        days, hol = {0, 1, 2, 3, 4}, set()
    items = [view_row(it, cfg, days, hol) for it in read_items(root).get('items') or [] if it['status'] in ('open', 'looks-done')]
    threads = {t['id']: t for t in read_threads(root).get('threads') or []}
    items.sort(key=lambda r: (LEVELS.index(r['priority']), str(r.get('thread') or '~'), TYPES.index(r['type']), r['first-aware']))
    lines = store.page_head(path(root, 'Tracker.md'), 'tracker-view', today().isoformat()) + ['visibility: private', '---', '', '# Tracker', '',
             'Written by `tracker.py`; do not edit. Private: for the user only.', '']
    current = None
    for r in items:
        head = (r['priority'], r.get('thread'))
        if head != current:
            current = head
            t = threads.get(r.get('thread'))
            lines += ['', f'## {r["priority"].capitalize()}' + (f' · {t["title"]}' if t else ''), '']
        bits = [r['type']]
        if r.get('person'):
            bits.append(r['person'])
        if r.get('due'):
            bits.append(f'due {r["due"]}' + (' (past due)' if r['past-due'] else ''))
        bits.append(f'{r["age-days"]}d old')
        if r['status'] == 'looks-done':
            bits.append('looks done')
        src = r['sources'][0].get('citation') or r['sources'][0].get('link')
        lines.append(f'- {r["id"]} {r["text"]} ({"; ".join(bits)}) — {src}')
    tlines = store.page_head(path(root, 'Threads.md'), 'tracker-threads', today().isoformat()) + ['visibility: private', '---', '', '# Threads', '',
              'Written by `tracker.py`; do not edit. Private: for the user only.', '']
    for state in THREAD_STATES:
        rows = [t for t in threads.values() if t['state'] == state]
        if rows:
            tlines += ['', f'## {state.capitalize()}', '']
            for t in rows:
                last = t['notes'][-1] if t['notes'] else None
                tlines.append(f'- {t["id"]} {t["title"]}' + (f': {t["summary"]}' if t.get('summary') else '')
                              + (f' (last note {last["date"]})' if last else ''))
    tdir(root).mkdir(parents=True, exist_ok=True)
    store.write_text(path(root, 'Tracker.md'), '\n'.join(lines) + '\n')
    store.write_text(path(root, 'Threads.md'), '\n'.join(tlines) + '\n')
    return {'items': len(items), 'threads': len(threads)}


# ---------- check ----------

def cmd_check(root, fw):
    problems, notes = [], []
    try:
        settings(root, fw)
        data, threads = read_items(root), read_threads(root)
    except (VaultError, ValueError) as e:
        return {'problems': [str(e)], 'notes': []}, 1
    _, pages = relations(root, fw)
    tids = {t['id'] for t in threads.get('threads') or []}
    for it in data.get('items') or []:
        if it['status'] not in ('open', 'looks-done'):
            continue
        if it.get('person') and it['person'] not in pages:
            problems.append(f'{it["id"]}: person {it["person"]} has no contact page')
        if it.get('thread') and it['thread'] not in tids:
            problems.append(f'{it["id"]}: thread {it["thread"]} doesn\'t exist')
    runs = read_state(root).get('runs') or []
    if runs and runs[-1]['status'] != 'complete':
        notes.append(f'the last run ({runs[-1]["id"]}) is {runs[-1]["status"]}: the next run redoes its window')
    return {'problems': problems, 'notes': notes, 'items': len(data.get('items') or [])}, 1 if problems else 0


# ---------- main ----------

def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if '--now' in argv:
        global TODAY
        TODAY = day(option(argv, '--now'))
    cmds = ('run', 'cursor', 'add', 'list', 'edit', 'note', 'looks-done', 'close', 'report', 'threads', 'mentions',
            'promote', 'view', 'check')
    if not argv or argv[0] not in cmds:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    cmd, args = argv[0], argv[1:]
    try:
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        needs_id = ('edit', 'note', 'looks-done', 'close', 'promote')
        if cmd in needs_id and not pos:
            emit({'error': f'{cmd} needs <id>'}, 2)
        if cmd == 'run':
            if not pos or pos[0] not in ('start', 'finish', 'status'):
                emit({'error': 'run needs start, finish or status'}, 2)
            emit(cmd_run(root, fw, pos[0], args))
        if cmd == 'cursor':
            if not pos or pos[0] not in ('get', 'set'):
                emit({'error': 'cursor needs get or set'}, 2)
            emit(cmd_cursor(root, pos[0], args))
        if cmd == 'add':
            emit(cmd_add(root, fw, option(args, '--file')))
        if cmd == 'list':
            emit(cmd_list(root, fw, args))
        if cmd == 'edit':
            emit(cmd_edit(root, fw, pos[0], multi(args, '--set')))
        if cmd == 'note':
            emit(cmd_note(root, fw, pos[0], option(args, '--text')))
        if cmd == 'looks-done':
            emit(cmd_looks_done(root, fw, pos[0], option(args, '--evidence'), option(args, '--link')))
        if cmd == 'close':
            emit(cmd_close(root, fw, pos[0], option(args, '--status'), '--by-user' in args))
        if cmd == 'report':
            emit(cmd_report(root, fw))
        if cmd == 'threads':
            if not pos:
                emit({'error': 'threads needs add, note, status, list, show or suggest'}, 2)
            emit(cmd_threads(root, fw, pos[0], args))
        if cmd == 'mentions':
            if not pos:
                emit({'error': 'mentions needs add or recommend'}, 2)
            emit(cmd_mentions(root, fw, pos[0], args))
        if cmd == 'promote':
            emit(cmd_promote(root, fw, pos[0], option(args, '--card')))
        if cmd == 'view':
            emit(render(root, fw))
        if cmd == 'check':
            emit(*cmd_check(root, fw))
    except (VaultError, store.LockTimeout, OSError, ValueError) as e:
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
