"""Meeting Library: series matching, the per-meeting store, summaries, queries and the sync bookkeeping.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/meeting-library/scripts/library.py <command> --vault <root>

match --items <file> [--now D]    pass 1: series, type and confidence for each listed item (JSON list of title,
                                  start, end, event-id, recurring-id, attendees, item-id, source); unclear items get
                                  a guess from the attendees; ignored, rejected and already stored items are marked;
                                  holiday and time-off events (kind) are no meetings, and meetings on those days
                                  are marked day-off; each item keeps its end, recurring-id and attendees
offered --answer skip|later|keep|track (--title T | --event-id E | --recurring-id R) [--date D]
                                  remember the answer to an unmatched meeting's offer, so it isn't asked again
                                  (later: asked again once a week has passed since the answer); match marks it "ask": false
window [--since YYYY-MM-DD] [--now YYYY-MM-DD]
                                  the sync window: from, to (today, or --now), and whether this is the first sync
add --meta <file>                 store a meeting or add files to it (JSON: series, title, start, end, event-id,
                                  recurring-id, attendees, visibility, project, files: [{path, kind, source,
                                  item-id, modified}]); a changed cloud copy becomes a new dated version; on a
                                  stored meeting, empty end, event-id, recurring-id, project and attendees are
                                  filled from the JSON (listed as filled)
summary <meeting> --file <file>   check the summary JSON and write summary.json and summary.md
reject <meeting> --reason <text>  mark a wrong match rejected, drop its files, never match it again
used <meeting> --by <page>        [--mark <name>] record that an output drew on the meeting (listed when its
                                  sources change); --mark also sets a processed marker, e.g. --mark ingested
relabel --series <key>            apply the series' visibility from settings to its stored meetings
status                            meetings by status: unfinished, waiting for a recording, past the retry window
finish [--to YYYY-MM-DD]          end of a sync: mark meetings past the retry window no-recording, record the window
query [--person X] [--owner X] [--series K] [--type T] [--project P] [--text W] [--since D] [--until D]
      [--audience LABEL] [--meeting M]   items from summaries, each with citation, visibility and path
show <meeting> [--files]          one meeting's record and summary
index                             rebuild index.json and Meeting Index.md from the folders
migrate                           meeting transcripts already in Raw/, to choose which to register

<meeting> is the folder path under Work/Meetings/ ("<series>/<YYYY-MM-DD> <title>"). Settings:
_2b/config/meeting-library.json. See modules/meeting-library/module.md. Output is JSON on stdout.
Any command takes --now D: the date taken as today (tests, catching up).
Exit codes: 0 done, 1 error or problems found, 2 usage.
"""
import hashlib, json, re, shutil, sys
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

NAME = 'meeting-library'
STORE = Path('Work') / 'Meetings'
FLAGS = {'--files'}
STATUSES = ['needs-notes', 'needs-summary', 'summarized', 'rejected', 'no-recording']
ONE_ON_ONE = ('1on1-user-leads', '1on1-other-leads')
ITEM_KINDS = [('key-points', 'key-point'), ('decisions', 'decision'), ('tasks', 'task'), ('open-questions', 'open-question')]
FM = re.compile(r'---\r?\n(.*?)\r?\n---\r?\n', re.S)


# ---------- basics ----------

TODAY = None  # --now D: the date taken as today


def now_date():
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


def settings(root, fw):
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), default={}) or {}
    over = config.overrides_of(data)
    problems = config.validate(over, schema)
    if problems:
        raise VaultError(f'_2b/config/{NAME}.json has errors: ' + '; '.join(map(str, problems[:3])))
    return config.merge(config.defaults(schema), over)


def series_map(cfg):
    return {s['key']: s for s in cfg.get('series') or []}


def day(s):
    """A YYYY-MM-DD date from a date or ISO date-time string."""
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        raise VaultError(f'not a date: {s}')


def norm(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip().lower()


def ident(s):
    """An identifier for comparison: lowercased email or name, 'email:' and similar prefixes removed."""
    s = norm(s)
    m = re.match(r'[a-z][a-z0-9-]*:(.+)$', s)
    return m[1].strip() if m and '@' not in s.split(':', 1)[0] else s


def safe_name(s):
    """The kernel's filesystem-safe title: " / " becomes " - ", another / " per "; : between digits "-"
    ("1:1"), another " -"; other unsafe characters go."""
    s = re.sub(r'\s+/\s+', ' - ', str(s)).replace('/', ' per ')
    s = re.sub(r'(?<=\d):(?=\d)', '-', s).replace(':', ' -')
    s = re.sub(r'[<>"\\|?*#^\[\]\x00-\x1f]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip(' .')[:80] or 'Meeting'


def lib(root):
    return Path(root) / STORE


def meeting_dir(root, rel):
    base = lib(root).resolve()
    p = (base / rel).resolve()
    if base not in p.parents or not (p / 'meeting.json').is_file():
        raise VaultError(f'no meeting at Work/Meetings/{rel}')
    return p


def rel_of(root, p):
    return Path(p).resolve().relative_to(lib(root).resolve()).as_posix()


def load_items(path):
    p = Path(path)
    if not p.is_file():
        raise VaultError(f'{path} is a folder, not a file' if Path(path).is_dir() else f'no file {path}')
    try:
        return json.loads(store.read_text(p, None))
    except ValueError as e:
        raise VaultError(f'{path} is not JSON: {e}')


def enabled(root):
    lock = store.read_json(Path(root) / '_2b' / 'lock.json', default={}) or {}
    return set(lock.get('enabled') or [])


# ---------- people (Professional Base when enabled, names otherwise) ----------

class People:
    """Resolves attendees to page names. With Professional Base enabled, through its people.py (ids, email first);
    otherwise by page name in Contacts/ or People/. Unresolved values stay as given."""

    def __init__(self, root, fw, cfg):
        self.root, self.fw = Path(root), Path(fw)
        self.user = {ident(x) for x in cfg.get('user-ids') or []}
        self.pages, self.by_id, self.recs = {}, {}, {}
        for folder in ('Contacts', 'People'):
            for p in sorted((self.root / folder).glob('*.md')):
                if not p.name.startswith('_'):
                    self.pages[norm(p.stem)] = p.stem
        self.base = None
        if 'professional-base' in enabled(root) and (self.fw / 'modules' / 'professional-base' / 'scripts' / 'people.py').is_file():
            sys.path.insert(0, str(self.fw / 'modules' / 'professional-base' / 'scripts'))
            import people as base  # noqa: E402
            self.base = base
            for name, rec in base.people(self.root).items():
                self.recs[name] = rec['fm']
                for field in ('ids', 'ids-unverified'):
                    for x in base.as_list(rec['fm'].get(field)):
                        self.by_id.setdefault(ident(x), name)
                if rec['fm'].get('self') in (True, 'true'):
                    self.user |= {ident(x) for x in base.as_list(rec['fm'].get('ids'))} | {norm(name)}

    def resolve(self, value):
        v = ident(value)
        if v in self.by_id:
            return self.by_id[v]
        return self.pages.get(v)

    def is_user(self, value):
        v = ident(value)
        return v in self.user or (self.resolve(value) and norm(self.resolve(value)) in self.user)

    def field(self, page, key):
        fm = self.recs.get(page) or {}
        vals = self.base.as_list(fm.get(key)) if self.base else []
        return [self.base.link_name(x) if self.base else x for x in vals]

    def user_page(self):
        for name, fm in self.recs.items():
            if fm.get('self') in (True, 'true'):
                return name
        return None


def contexts(root, fw):
    try:
        reg = store.read_json(Path(root) / '_2b' / 'config' / 'sources.json', default={}) or {}
    except ValueError:
        return []
    return reg.get('contexts') or []


# ---------- index ----------

def read_meeting(p):
    return store.read_json(Path(p) / 'meeting.json', default={}) or {}


def all_meetings(root):
    out = []
    for mj in sorted(lib(root).glob('*/*/meeting.json')):
        m = read_meeting(mj.parent)
        m['_dir'] = mj.parent
        out.append(m)
    return out


def index_path(root):
    return lib(root) / 'index.json'


def rebuild(root, cfg):
    """index.json (keeping last-sync and rejected) and Meeting Index.md, from the meeting folders."""
    rows = []
    for m in all_meetings(root):
        rows.append({'meeting': rel_of(root, m['_dir']), 'series': m.get('series'), 'title': m.get('title'),
                     'start': m.get('start'), 'type': m.get('type'), 'visibility': m.get('visibility', 'private'),
                     'status': m.get('status'), 'event-id': m.get('event-id'), 'item-ids': m.get('item-ids') or []})
    rows.sort(key=lambda r: str(r.get('start') or ''), reverse=True)

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data['meetings'] = rows
        data.setdefault('rejected', [])
        return data
    data = store.update_json(index_path(root), apply, default={})
    names = series_map(cfg)
    page = lib(root) / 'Meeting Index.md'
    m = re.search(r'^created: (\S+)$', store.read_text(page, None), re.M) if page.is_file() else None
    today = now_date().isoformat()
    lines = ['---', 'type: system', f'created: {m[1] if m else today}', f'updated: {today}', 'tags: [type/system]',
             'aliases: []', 'visibility: private', 'generated-by: library.py', '---', '',
             '# Meeting Index', '', 'Written by `library.py`; do not edit. Newest first.', '']
    for r in rows:
        label = (names.get(r['series']) or {}).get('name') or r['series']
        target = f'{r["meeting"]}/summary.md' if r['status'] == 'summarized' else f'{r["meeting"]}/meeting.json'
        lines.append(f'- {str(r["start"])[:10]} · {label} · [{r["title"]}](<{target}>) · {r["status"]} · {r["visibility"]}')
    lib(root).mkdir(parents=True, exist_ok=True)
    store.write_text(page, '\n'.join(lines) + '\n')
    old = lib(root) / 'INDEX.md'  # its name before 3.2, which clashed with Wiki/Index.md
    if old.is_file():
        t = store.read_text(old, None)
        if 'generated-by: library.py' in t or t.lstrip().startswith('# Meeting Library'):
            old.unlink()  # only the script's own page, never a page the user wrote
    return data


def index_data(root):
    return store.read_json(index_path(root), default={}) or {}


# ---------- match ----------

def title_hit(rule, title):
    want = norm(rule.get('title'))
    if not want:
        return None
    return norm(title) == want if rule.get('title-mode') == 'exact' else want in norm(title)


def attendee_hit(rule, attendees):
    want = {ident(x) for x in rule.get('attendees') or []}
    if not want:
        return None
    have = {ident(x) for x in attendees}
    return len(want & have) * 2 >= len(want)


def match_one(item, cfg, idx, people, ctxs, today=None):
    title, start = item.get('title') or '', item.get('start')
    attendees = item.get('attendees') or []
    out = {'title': title, 'start': start, 'series': None, 'type': None, 'confidence': 'none', 'reason': ''}
    for k in ('end', 'item-id', 'event-id', 'recurring-id', 'attendees', 'source'):
        if item.get(k):
            out[k] = item[k]
    if item.get('kind') in DAY_OFF_KINDS:
        out['reason'] = 'a holiday or time off on the calendar, not a meeting'
        out['day-off-event'] = True
        return out
    rejected = {(r.get('event-id'), r.get('item-id')) for r in idx.get('rejected') or []}
    rej_events = {e for e, _ in rejected if e}
    rej_items = {i for _, i in rejected if i}
    if (item.get('event-id') and item['event-id'] in rej_events) or (item.get('item-id') and item['item-id'] in rej_items):
        out['reason'] = 'rejected earlier as a wrong match'
        out['rejected'] = True
        return out
    for ig in cfg.get('ignored') or []:
        if ((ig.get('event-id') and ig['event-id'] == item.get('event-id'))
                or (ig.get('recurring-id') and ig['recurring-id'] == item.get('recurring-id'))
                or (ig.get('title') and norm(ig['title']) in norm(title))):
            out['reason'] = 'on the ignored list'
            out['ignored'] = True
            return out
    for r in idx.get('meetings') or []:
        if (item.get('event-id') and r.get('event-id') == item['event-id']) or \
                (item.get('item-id') and item['item-id'] in (r.get('item-ids') or [])):
            out['stored'] = r['meeting']
            break
    live = [s for s in cfg.get('series') or [] if s.get('status') != 'closed'
            and not (s.get('not-before') and start and day(start) < day(s['not-before']))]
    rid = item.get('recurring-id')
    # the recurring event first, across every series; only then titles and attendees
    exact = [s for s in live if rid and (s.get('match') or {}).get('recurring-id') == rid]
    for s in exact + [s for s in live if s not in exact]:
        rule = s.get('match') or {}
        hit = None
        if rule.get('recurring-id') and rule['recurring-id'] == rid:
            hit = ('high', 'recurring event')
        elif rid and rule.get('recurring-id'):
            continue  # a series tied to another recurring event never matches this one
        else:
            t, a = title_hit(rule, title), attendee_hit(rule, attendees)
            if t and a:
                hit = ('high', 'title and attendees')
            elif t and a is None:
                hit = ('high' if rule.get('title-mode') == 'exact' else 'low', 'title')
            elif a and t is None:
                hit = ('low', 'attendees')
        if hit:
            out.update(series=s['key'], type=s.get('type'), confidence=hit[0], reason=hit[1],
                       visibility=s.get('visibility', 'private'))
            return out
    out['reason'] = 'no series matched'
    out['guess'] = guess(title, attendees, people, ctxs)
    keys = offer_keys(item)
    seen = next((o for o in reversed(idx.get('offered') or []) if o.get('key') in keys), None)
    if seen:
        out['offered'] = {'answer': seen['answer'], 'date': seen['date']}
        later_due = seen['answer'] == 'later' and (today or now_date()) >= day(seen['date']) + timedelta(days=7)
        out['ask'] = bool(later_due)
    else:
        out['ask'] = True
    return out


DAY_OFF_KINDS = ('holiday', 'out-of-office')


def offer_key(item):
    """What an offer is remembered by: the recurring event, else the event, else the title."""
    if item.get('recurring-id'):
        return f'recurring:{item["recurring-id"]}'
    if item.get('event-id'):
        return f'event:{item["event-id"]}'
    return f'title:{norm(item.get("title") or "")}'


def offer_keys(item):
    """Every key an earlier answer about this item could be stored under: its recurring event, its event and
    its title (an answer given with --title only still matches the calendar event)."""
    keys = []
    if item.get('recurring-id'):
        keys.append(f'recurring:{item["recurring-id"]}')
    if item.get('event-id'):
        keys.append(f'event:{item["event-id"]}')
    if item.get('title'):
        keys.append(f'title:{norm(item["title"])}')
    return keys


def cmd_offered(root, fw, args):
    answer = option(args, '--answer')
    if answer not in ('skip', 'later', 'keep', 'track'):
        raise VaultError('--answer must be skip, later, keep or track (never ask again goes on the ignored list)')
    item = {'title': option(args, '--title'), 'event-id': option(args, '--event-id'), 'recurring-id': option(args, '--recurring-id')}
    if not any(item.values()):
        raise VaultError('offered needs --title, --event-id or --recurring-id')
    rec = {'key': offer_key(item), 'title': item['title'], 'answer': answer, 'date': option(args, '--date') or now_date().isoformat()}

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data['offered'] = [o for o in data.get('offered') or [] if o.get('key') != rec['key']] + [rec]
        return data
    store.update_json(index_path(root), apply, default={})
    return {'offered': rec}


def guess(title, attendees, people, ctxs):
    """The attendee fallback (D74): a meeting type and context, or unclear."""
    others = [a for a in attendees if not people.is_user(a)]
    names = [people.resolve(a) or a for a in others]
    me = people.user_page()
    if len(others) == 1 and me:
        other = names[0]
        if other in people.field(me, 'reports'):
            return {'type': '1on1-user-leads', 'with': other}
        chain, seen, cur = set(), set(), me
        while cur and cur not in seen:
            seen.add(cur)
            mgr = (people.field(cur, 'manager') or [None])[0]
            if mgr:
                chain.add(mgr)
            cur = mgr
        if other in chain:
            return {'type': '1on1-other-leads', 'with': other}
    if others:
        group_hits = []
        for c in ctxs:
            members = {norm(x) for x in c.get('members') or []}
            if c.get('kind') == 'group' and members:
                share = sum(1 for n in names if norm(n) in members) / len(names)
                if share > 0.5:
                    group_hits.append((share, c['id']))
        if group_hits:
            return {'type': 'standing-group', 'context': max(group_hits)[1]}
        if len(others) >= 2:
            for c in ctxs:
                if c.get('kind') == 'project' and c.get('name') and norm(c['name']) in norm(title):
                    return {'type': 'project', 'context': c['id']}
    return {'type': 'unclear'}


def cmd_match(root, fw, items_file, now=None):
    cfg = settings(root, fw)
    items = load_items(items_file)
    if not isinstance(items, list):
        raise VaultError('--items must hold a JSON list')
    idx, people, ctxs = index_data(root), People(root, fw, cfg), contexts(root, fw)
    today = day(now) if now else now_date()
    res = [match_one(i, cfg, idx, people, ctxs, today) for i in items]
    off = {day(i['start']) for i in items if i.get('kind') in DAY_OFF_KINDS and i.get('start')}
    for r in res:
        if r['start'] and not r.get('day-off-event') and day(r['start']) in off:
            r['day-off'] = True  # a meeting on a day off: stored only if a recording or notes turn up
    return {'items': res,
            'unclear': sum(1 for r in res if not r['series'] and r.get('ask') and not r.get('ignored') and not r.get('rejected')
                           and not r.get('day-off-event') and not r.get('day-off')),
            'low-confidence': sum(1 for r in res if r['confidence'] == 'low')}


# ---------- window ----------

def cmd_window(root, fw, since, now=None):
    cfg = settings(root, fw)
    today = day(now) if now else now_date()
    last = index_data(root).get('last-sync')
    if since:
        frm, first = day(since), False
    elif last:
        frm, first = day(last) - timedelta(days=cfg['sync']['overlap-days']), False
    else:
        frm, first = today - timedelta(days=cfg['sync']['first-window-days']), True
    return {'from': frm.isoformat(), 'to': today.isoformat(), 'first': first, 'last-sync': last}


# ---------- add ----------

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cmd_add(root, fw, meta_file):
    cfg = settings(root, fw)
    meta = load_items(meta_file)
    if not isinstance(meta, dict):
        raise VaultError('--meta must hold a JSON object')
    for k in ('title', 'start'):
        if not meta.get(k):
            raise VaultError(f'--meta needs {k}')
    start = day(meta['start'])
    series = meta.get('series') or 'handed-over'
    smap = series_map(cfg)
    s = smap.get(series)
    if not s and series != 'handed-over':
        raise VaultError(f'unknown series {series}: add it with meeting-series first, or leave series out for a handed-over meeting')
    vis = meta.get('visibility') or (s or {}).get('visibility') or 'private'
    visibility.parse(vis)
    people = People(root, fw, cfg)
    with store.lock(index_path(root)):
        existing = None
        for m in all_meetings(root):
            if (meta.get('event-id') and m.get('event-id') == meta['event-id']) or \
                    (m.get('series') == series and str(m.get('start')) == str(meta['start'])):
                existing = m
                break
        filled = []
        if existing:
            d, rec, created = existing['_dir'], {k: v for k, v in existing.items() if k != '_dir'}, False
            # a meeting stored with fewer details (from notes, say) takes the calendar's when they turn up
            for k in ('end', 'event-id', 'recurring-id', 'project'):
                if not rec.get(k) and meta.get(k):
                    rec[k] = meta[k]
                    filled.append(k)
            if not rec.get('attendees') and meta.get('attendees'):
                rec['attendees'] = attendee_list(meta['attendees'], people)
                filled.append('attendees')
        else:
            d = lib(root) / safe_name(series) / f'{start.isoformat()} {safe_name(meta["title"])}'
            n = 2
            while d.exists():
                d = lib(root) / safe_name(series) / f'{start.isoformat()} {safe_name(meta["title"])} {n}'
                n += 1
            attendees = attendee_list(meta.get('attendees') or [], people)
            rec = {'title': meta['title'], 'series': series, 'type': meta.get('type') or (s or {}).get('type') or 'other',
                   'start': meta['start'], 'end': meta.get('end'), 'event-id': meta.get('event-id'),
                   'recurring-id': meta.get('recurring-id'), 'attendees': attendees, 'visibility': vis,
                   'project': meta.get('project') or (s or {}).get('project'), 'files': [], 'item-ids': [],
                   'status': 'needs-notes', 'processed': {}, 'used-by': [], 'added': now_date().isoformat()}
            created = True
        d.mkdir(parents=True, exist_ok=True)
        added, unchanged, versions = [], [], []
        for f in meta.get('files') or []:
            src = Path(f.get('path') or '')
            if not src.is_file():
                raise VaultError(f'{src} is a folder, not a file' if Path(src).is_dir() else f'no file {src}')
            kind = f.get('kind') or 'other'
            if kind not in ('transcript', 'notes', 'other'):
                raise VaultError(f'file kind must be transcript, notes or other, not {kind}')
            digest = sha(src)
            same_source = [x for x in rec['files'] if x['kind'] == kind and x.get('source') == f.get('source')
                           and x.get('item-id') == f.get('item-id')]
            if any(x['sha256'] == digest for x in same_source):
                unchanged.append(src.name)
                continue
            stamp = day(f['modified']).isoformat() if f.get('modified') else now_date().isoformat()
            ext = src.suffix or '.txt'
            name, n = f'{kind} {stamp}{ext}', 2
            while (d / name).exists():
                name, n = f'{kind} {stamp} {n}{ext}', n + 1
            shutil.copyfile(src, d / name)
            entry = {'file': name, 'kind': kind, 'source': f.get('source'), 'item-id': f.get('item-id'),
                     'modified': f.get('modified'), 'copied': now_date().isoformat(), 'sha256': digest}
            if same_source:
                entry['replaces'] = same_source[-1]['file']
                versions.append(name)
            rec['files'].append(entry)
            if f.get('item-id') and f['item-id'] not in rec['item-ids']:
                rec['item-ids'].append(f['item-id'])
            added.append(name)
        review = []
        if added and rec['status'] != 'rejected':
            if rec['status'] == 'summarized' and versions:
                review = rec.get('used-by') or []
            rec['status'] = 'needs-summary' if rec['status'] in ('needs-notes', 'no-recording', 'summarized') else rec['status']
        store.write_json(d / 'meeting.json', rec)
    rebuild(root, cfg)
    out = {'meeting': rel_of(root, d), 'created': created, 'status': rec['status'], 'added': added,
           'unchanged': unchanged, 'new-versions': versions, 'outputs-to-review': review}
    if filled:
        out['filled'] = filled
    return out


def attendee_list(values, people):
    out = []
    for a in values:
        page = people.resolve(a)
        out.append({'value': a, 'page': page} if page else {'value': a})
    return out


# ---------- summary ----------

def quotes_too_long(text, limit):
    found = [a or b for a, b in re.findall(r'"([^"]+)"|\u201c([^\u201d]+)\u201d', text)]
    return [q for q in found if len(q.split()) > limit]


def check_summary(s, files, limit):
    problems = []
    if not isinstance(s, dict):
        return ['the summary must be a JSON object']
    if not isinstance(s.get('overview'), str) or not s['overview'].strip():
        problems.append('overview: one or two sentences are required')
    for key, _ in ITEM_KINDS:
        items = s.get(key, [])
        if not isinstance(items, list):
            problems.append(f'{key}: must be a list')
            continue
        for i, it in enumerate(items):
            where = f'{key}[{i}]'
            if not isinstance(it, dict) or not str(it.get('text') or '').strip():
                problems.append(f'{where}: needs text')
                continue
            if not isinstance(it.get('people', []), list):
                problems.append(f'{where}: people must be a list')
            if key == 'tasks':
                if not str(it.get('owner') or '').strip():
                    problems.append(f'{where}: needs an owner, or "unclear" when the meeting didn\'t make it clear')
                if it.get('due'):
                    try:
                        day(it['due'])
                    except VaultError:
                        problems.append(f'{where}: due must be YYYY-MM-DD, and only when one was said')
            for q in quotes_too_long(it['text'], limit):
                problems.append(f'{where}: quote over {limit} words ("{q[:40]}..."): paraphrase it')
    for q in quotes_too_long(s.get('overview') or '', limit):
        problems.append(f'overview: quote over {limit} words: paraphrase it')
    read = s.get('sources-read')
    if not isinstance(read, list) or not read:
        problems.append('sources-read: list the meeting files the summary came from')
    else:
        for f in read:
            if f not in files:
                problems.append(f'sources-read: {f} is not a file of this meeting')
    return problems


def render(rec, s, label):
    def items(key, title):
        rows = s.get(key) or []
        if not rows:
            return []
        out = [f'## {title}', '']
        for it in rows:
            extra = []
            if key == 'tasks':
                extra.append(f'owner: {it.get("owner")}')
                if it.get('due'):
                    extra.append(f'due {it["due"]}')
            if it.get('people'):
                extra.append('people: ' + ', '.join(it['people']))
            out.append(f'- {it["text"]}' + (f' ({"; ".join(extra)})' if extra else ''))
        return out + ['']
    head = ['---', 'type: meeting-summary', f'series: {rec.get("series")}', f'date: {str(rec.get("start"))[:10]}',
            f'visibility: {rec.get("visibility", "private")}', f'citation: "{label}"', '---', '',
            f'# {rec.get("title")} ({str(rec.get("start"))[:10]})', '', s['overview'].strip(), '']
    body = (items('key-points', 'Key points') + items('decisions', 'Decisions') + items('tasks', 'Tasks')
            + items('open-questions', 'Open questions'))
    tail = ['Sources read: ' + ', '.join(s['sources-read'])]
    return '\n'.join(head + body + tail) + '\n'


def citation(rec, cfg):
    s = series_map(cfg).get(rec.get('series')) or {}
    return f'{s.get("name") or rec.get("title")} {str(rec.get("start"))[:10]}'


def cmd_summary(root, fw, rel, file):
    cfg = settings(root, fw)
    d = meeting_dir(root, rel)
    rec = read_meeting(d)
    if rec.get('status') == 'rejected':
        raise VaultError('this meeting was rejected; nothing to summarize')
    s = load_items(file)
    problems = check_summary(s, {f['file'] for f in rec.get('files') or []}, cfg['summary']['max-quote-words'])
    if problems:
        return {'meeting': rel, 'written': False, 'problems': problems}, 1
    s = {k: s.get(k, [] if k != 'overview' else '') for k in ['overview'] + [k for k, _ in ITEM_KINDS] + ['sources-read']}
    s['summarized'] = now_date().isoformat()
    store.write_json(d / 'summary.json', s)
    store.write_text((d / 'summary.md'), render(rec, s, citation(rec, cfg)))
    rec['status'] = 'summarized'
    rec.setdefault('processed', {})['summarized'] = s['summarized']
    store.write_json(d / 'meeting.json', rec)
    rebuild(root, cfg)
    return {'meeting': rel, 'written': True, 'citation': citation(rec, cfg),
            'decisions': len(s['decisions']), 'tasks': len(s['tasks']),
            'unclear-owners': sum(1 for t in s['tasks'] if norm(t.get('owner')) == 'unclear')}, 0


# ---------- reject, used ----------

def cmd_reject(root, fw, rel, reason):
    if not reason:
        raise VaultError('--reason is required')
    cfg = settings(root, fw)
    d = meeting_dir(root, rel)
    rec = read_meeting(d)
    dropped = []
    for f in rec.get('files') or []:
        p = d / f['file']
        if p.exists():
            p.unlink()
            dropped.append(f['file'])
    for name in ('summary.json', 'summary.md'):
        if (d / name).exists():
            (d / name).unlink()
            dropped.append(name)
    rec.update(status='rejected', reason=reason, files=[], rejected=now_date().isoformat())
    store.write_json(d / 'meeting.json', rec)

    def apply(data):
        data = data if isinstance(data, dict) else {}
        entries = data.setdefault('rejected', [])
        if rec.get('event-id'):
            entries.append({'event-id': rec['event-id'], 'reason': reason})
        for i in rec.get('item-ids') or []:
            entries.append({'item-id': i, 'reason': reason})
        return data
    store.update_json(index_path(root), apply, default={})
    rebuild(root, cfg)
    return {'meeting': rel, 'rejected': True, 'dropped': dropped}


def cmd_used(root, fw, rel, page, mark):
    if not page:
        raise VaultError('--by <page> is required')
    d = meeting_dir(root, rel)
    rec = read_meeting(d)
    if page not in rec.setdefault('used-by', []):
        rec['used-by'].append(page)
    if mark:
        if not re.fullmatch(r'[a-z][a-z0-9-]*', mark):
            raise VaultError('--mark must be a lowercase name, e.g. ingested')
        rec.setdefault('processed', {})[mark] = {'date': now_date().isoformat(), 'by': page}
    store.write_json(d / 'meeting.json', rec)
    return {'meeting': rel, 'used-by': rec['used-by'], 'processed': rec.get('processed', {})}


def cmd_relabel(root, fw, key):
    cfg = settings(root, fw)
    s = series_map(cfg).get(key)
    if not s:
        raise VaultError(f'unknown series {key}')
    label = s.get('visibility') or 'private'
    visibility.parse(label)
    changed = []
    for m in all_meetings(root):
        if m.get('series') != key or m.get('visibility', 'private') == label:
            continue
        rec = {k: v for k, v in m.items() if k != '_dir'}
        rec['visibility'] = label
        store.write_json(m['_dir'] / 'meeting.json', rec)
        summ = store.read_json(m['_dir'] / 'summary.json', default=None)
        if summ:
            store.write_text((m['_dir'] / 'summary.md'), render(rec, summ, citation(rec, cfg)))
        changed.append(rel_of(root, m['_dir']))
    rebuild(root, cfg)
    return {'series': key, 'visibility': label, 'changed': changed}


# ---------- status, finish ----------

def overdue(rec, cfg, today):
    return rec.get('status') == 'needs-notes' and day(rec['start']) + timedelta(days=cfg['sync']['retry-days']) < today


def cmd_status(root, fw):
    cfg = settings(root, fw)
    today = now_date()
    groups = {s: [] for s in STATUSES}
    past = []
    for m in all_meetings(root):
        rel = rel_of(root, m['_dir'])
        groups.setdefault(m.get('status'), []).append(rel)
        if overdue(m, cfg, today):
            past.append(rel)
    idx = index_data(root)
    return {'counts': {k: len(v) for k, v in groups.items()}, 'needs-summary': groups['needs-summary'],
            'needs-notes': groups['needs-notes'], 'past-retry-window': past, 'last-sync': idx.get('last-sync'),
            'series': len(cfg.get('series') or [])}


def cmd_finish(root, fw, to):
    cfg = settings(root, fw)
    today = now_date()
    marked = []
    for m in all_meetings(root):
        if overdue(m, cfg, today):
            rec = {k: v for k, v in m.items() if k != '_dir'}
            rec['status'] = 'no-recording'
            store.write_json(m['_dir'] / 'meeting.json', rec)
            marked.append(rel_of(root, m['_dir']))
    stamp = day(to).isoformat() if to else today.isoformat()

    def apply(data):
        data = data if isinstance(data, dict) else {}
        data['last-sync'] = stamp
        return data
    store.update_json(index_path(root), apply, default={})
    rebuild(root, cfg)
    st = cmd_status(root, fw)
    return {'last-sync': stamp, 'marked-no-recording': marked, 'unfinished': st['needs-summary'],
            'waiting-for-recording': st['needs-notes'], 'counts': st['counts']}


# ---------- query, show ----------

def matches_person(values, person):
    p = norm(person)
    return any(norm(v) == p or ident(v) == ident(person) for v in values)


def cmd_query(root, fw, args):
    cfg = settings(root, fw)
    smap = series_map(cfg)
    person, owner = option(args, '--person'), option(args, '--owner')
    series, mtype, project = option(args, '--series'), option(args, '--type'), option(args, '--project')
    text, since, until = option(args, '--text'), option(args, '--since'), option(args, '--until')
    audience, only = option(args, '--audience'), option(args, '--meeting')
    if audience:
        visibility.parse(audience)
    people = People(root, fw, cfg)
    aliases = [person] if person else []
    if person:
        page = people.resolve(person)
        if page:
            aliases.append(page)
    results, held, meetings = [], 0, set()
    for m in all_meetings(root):
        rel = rel_of(root, m['_dir'])
        if only and rel != only:
            continue
        if m.get('status') != 'summarized':
            continue
        if series and m.get('series') != series:
            continue
        if mtype and m.get('type') != mtype:
            continue
        if project and norm(project) not in (norm(m.get('project')), norm(m.get('series')),
                                             norm((smap.get(m.get('series')) or {}).get('project'))):
            continue
        d0 = day(m['start'])
        if (since and d0 < day(since)) or (until and d0 > day(until)):
            continue
        vis = m.get('visibility', 'private')
        if audience and not visibility.allowed(vis, audience):
            held += 1
            continue
        s = store.read_json(m['_dir'] / 'summary.json', default={}) or {}
        attendees = [a.get('page') or a.get('value') for a in m.get('attendees') or []]
        one_on_one = m.get('type') in ONE_ON_ONE
        others = [a for a in attendees if not people.is_user(a)]
        for key, kind in ITEM_KINDS:
            for it in s.get(key) or []:
                names = list(it.get('people') or []) + ([it['owner']] if it.get('owner') else [])
                if owner and not (it.get('owner') and matches_person([it['owner']], owner)):
                    continue
                own_1on1 = one_on_one and person and any(matches_person([a], x) for a in others for x in aliases)
                if person and not (any(matches_person(names, x) for x in aliases) or own_1on1):
                    continue
                if text and norm(text) not in norm(it.get('text')):
                    continue
                row = {'meeting': rel, 'date': d0.isoformat(), 'series': m.get('series'), 'type': m.get('type'),
                       'kind': kind, 'text': it['text'], 'people': it.get('people') or [],
                       'citation': citation(m, cfg), 'visibility': vis,
                       'summary': (STORE / rel / 'summary.md').as_posix()}
                for k in ('owner', 'due'):
                    if it.get(k):
                        row[k] = it[k]
                if person and one_on_one and not own_1on1:
                    row['from-1on1-of'] = others[0] if others else None
                results.append(row)
                meetings.add(rel)
    results.sort(key=lambda r: r['date'], reverse=True)
    out = {'results': results, 'meetings': len(meetings)}
    if audience:
        out['held-back-meetings'] = held
    return out


def cmd_show(root, fw, rel, files):
    cfg = settings(root, fw)
    d = meeting_dir(root, rel)
    rec = read_meeting(d)
    out = {'meeting': rel, 'record': rec, 'citation': citation(rec, cfg),
           'summary': store.read_json(d / 'summary.json', default=None)}
    if files:
        out['files'] = [(STORE / rel / f['file']).as_posix() for f in rec.get('files') or []]
    return out


# ---------- migrate ----------

def cmd_migrate(root):
    out = []
    for p in sorted((Path(root) / 'Raw').glob('*.md')):
        text = p.read_text(encoding='utf-8', errors='replace')
        m = FM.match(text)
        if not m or not re.search(r'^source-type:\s*meeting-transcript\s*$', m[1], re.M):
            continue
        fm = dict(re.findall(r'^([a-z-]+):\s*(.*?)\s*(?:#.*)?$', m[1], re.M))
        out.append({'page': p.relative_to(root).as_posix(), 'meeting-date': fm.get('meeting-date') or None,
                    'platform': fm.get('platform') or None, 'participants': fm.get('participants') or None})
    return {'transcripts': out,
            'how': 'register one with add --meta, its path as a file of kind transcript; the Raw page stays as it is'}


# ---------- main ----------

def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if option(argv, '--now'):
        global TODAY
        TODAY = day(option(argv, '--now'))
    cmds = ('match', 'window', 'add', 'summary', 'reject', 'used', 'status', 'finish', 'query', 'show', 'index', 'migrate', 'relabel', 'offered')
    if not argv or argv[0] not in cmds:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    try:
        args = argv[1:]
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        cmd = argv[0]
        need = {'summary': 1, 'reject': 1, 'used': 1, 'show': 1}
        if cmd in need and len(pos) < need[cmd]:
            emit({'error': f'{cmd} needs <meeting>'}, 2)
        if cmd == 'match':
            if not option(args, '--items'):
                emit({'error': 'match needs --items <file>'}, 2)
            emit(cmd_match(root, fw, option(args, '--items'), option(args, '--now')))
        if cmd == 'window':
            emit(cmd_window(root, fw, option(args, '--since'), option(args, '--now')))
        if cmd == 'add':
            if not option(args, '--meta'):
                emit({'error': 'add needs --meta <file>'}, 2)
            emit(cmd_add(root, fw, option(args, '--meta')))
        if cmd == 'summary':
            if not option(args, '--file'):
                emit({'error': 'summary needs --file <file>'}, 2)
            emit(*cmd_summary(root, fw, pos[0], option(args, '--file')))
        if cmd == 'offered':
            emit(cmd_offered(root, fw, args))
        if cmd == 'reject':
            emit(cmd_reject(root, fw, pos[0], option(args, '--reason')))
        if cmd == 'used':
            emit(cmd_used(root, fw, pos[0], option(args, '--by'), option(args, '--mark')))
        if cmd == 'relabel':
            if not option(args, '--series'):
                emit({'error': 'relabel needs --series <key>'}, 2)
            emit(cmd_relabel(root, fw, option(args, '--series')))
        if cmd == 'status':
            emit(cmd_status(root, fw))
        if cmd == 'finish':
            emit(cmd_finish(root, fw, option(args, '--to')))
        if cmd == 'query':
            emit(cmd_query(root, fw, args))
        if cmd == 'show':
            emit(cmd_show(root, fw, pos[0], '--files' in args))
        if cmd == 'index':
            data = rebuild(root, settings(root, fw))
            emit({'meetings': len(data['meetings']), 'last-sync': data.get('last-sync')})
        if cmd == 'migrate':
            emit(cmd_migrate(root))
    except (VaultError, store.LockTimeout, OSError, ValueError) as e:
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
