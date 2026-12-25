"""Scheduling: what is due, triggers, the run lock, the clock's tick, and the reminder of what to call.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/core/scripts/schedule.py <command> --vault <root> [--now <ISO time>]

due                   what is due now: scheduled Routines/ jobs, pending triggers, playlists past their cadence
list                  jobs, triggers and the number of pending-queue items
add-trigger           reads one trigger (JSON) on stdin and adds it to Routines/Triggers.json; an identical
                      waiting trigger (operation, due time, event, context) is returned instead (existing: true)
update-trigger <id>   reads a JSON patch (when, expires, context, operation) on stdin, for a waiting trigger
drop-trigger <id>     [--reason <text>]
done <id>             [--result <text>] [--status done|held|failed|dropped] records a run; refuses one that
                      already ran (a job not due, or a trigger no longer waiting)
prune                 marks waiting triggers past their expiry as expired; removes finished ones older than
                      keep-finished-days
render                rewrites Routines/Triggers.md from Routines/Triggers.json
lock take|release     [--owner <text>] [--force] the run lock (_2b/run-due.lock)
tick                  what the user's scheduler calls every interval: starts the agent command only when
                      something is due, this machine is the one to run it, and no run holds the lock
reminder              the exact tick command for this machine, scheduler examples and the interval
check                 for health: settings, clock seen recently, overdue entries, a stuck lock

Job IDs are job:<page name>, trigger IDs t-<...>. Settings: _2b/config/schedule.json (core/config/schedule.schema.json).
See core/ops/schedule.md. Output is JSON on stdout. Exit codes: 0 done, 1 error or refused or problems found.
"""
import json, os, platform, re, shlex, subprocess, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import store  # noqa: E402
from vault import VaultError, framework_dir, machine, option, positional, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'schedule'
ZONE = None  # the vault's timezone setting (an IANA zone), set in main; None: this computer's
HOLIDAYS = set()  # the schedule's holiday dates, set in main; jobs skip them unless on-holidays: run
DAYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
UNITS = {'m': 'minutes', 'h': 'hours', 'd': 'days', 'w': 'weeks'}
DUR = re.compile(r'([+-]?)(\d+)\s*([mhdw])')
HHMM = re.compile(r'([01]?\d|2[0-3]):([0-5]\d)')
CADENCE = {'hourly': '1h', 'daily': '1d', 'weekly': '1w', 'fortnightly': '2w', 'biweekly': '2w', 'monthly': '30d'}
JOB_STATUSES = ['done', 'held', 'failed']
TRIGGER_STATUSES = ['done', 'held', 'failed', 'dropped']
PATCHABLE = {'when', 'expires', 'context', 'operation'}
FLAG_ARGS = {'--force'}
NOT_JOBS = {'Triggers.md', 'Pending.md'}


# ---------- times ----------

def duration(s):
    """timedelta for '15m', '2h', '1d', '1w', or a signed offset such as '-15m'."""
    m = DUR.fullmatch(str(s).strip().lower())
    if not m:
        raise VaultError(f'"{s}" is not a duration like 15m, 2h, 1d or 1w')
    d = timedelta(**{UNITS[m[3]]: int(m[2])})
    return -d if m[1] == '-' else d


def parse_time(s):
    """An ISO date-time; one without an offset is in the schedule's timezone (else this computer's)."""
    try:
        t = datetime.fromisoformat(str(s).strip())
    except ValueError:
        raise VaultError(f'"{s}" is not an ISO date and time (YYYY-MM-DDTHH:MM)')
    if t.tzinfo:
        return t.astimezone(ZONE) if ZONE else t
    return t.replace(tzinfo=ZONE) if ZONE else t.astimezone()


def set_zone(root, fw):
    """The schedule's timezone setting, so job times mean the user's clock, not this computer's."""
    global ZONE
    name = (settings(root, fw).get('timezone') or '').strip()
    if not name:
        return None
    try:
        from zoneinfo import ZoneInfo
        ZONE = ZoneInfo(name)
    except Exception:
        ZONE = None
        return f'timezone {name} is not known on this computer (install tzdata); using this computer\'s'
    return None


def set_holidays(root, fw):
    """The schedule's holiday dates; problems name entries that aren't YYYY-MM-DD dates."""
    global HOLIDAYS
    HOLIDAYS, bad = set(), []
    for d in settings(root, fw).get('holidays') or []:
        try:
            HOLIDAYS.add(date.fromisoformat(str(d)))
        except ValueError:
            bad.append(f'holiday "{d}" is not a YYYY-MM-DD date; ignored')
    return bad


def off_day(job, d):
    return d in HOLIDAYS and job.get('on-holidays') != 'run'


def iso(t):
    return t.isoformat(timespec='minutes')


def now_from(args):
    s = option(args, '--now')
    return parse_time(s) if s else (datetime.now(ZONE) if ZONE else datetime.now().astimezone())


def settings(root, fw):
    schema = config.load_schema(fw, NAME)
    data = store.read_json(config.config_file(root, NAME), None)
    return config.merge(config.defaults(schema), config.overrides_of(data))


# ---------- frontmatter ----------

FM = re.compile(r'\A---\r?\n(.*?)\r?\n---\r?\n', re.S)


def scalar(v):
    v = v.strip()
    if v == '':
        return None
    if v.startswith('[') and v.endswith(']'):
        return [scalar(x) for x in v[1:-1].split(',') if x.strip()]
    if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
        if v[0] == '"':
            try:
                return json.loads(v)
            except ValueError:
                pass
        return v[1:-1]
    return v


def frontmatter(text):
    """Flat YAML frontmatter: key: value, inline [a, b] lists and block '- x' lists."""
    m = FM.match(text)
    out, key = {}, None
    if not m:
        return out
    for line in m[1].splitlines():
        item = re.match(r'\s*-\s+(.*)$', line)
        if item and key and (out[key] is None or isinstance(out[key], list)):
            out[key] = (out[key] or []) + [scalar(item[1])]
            continue
        kv = re.match(r'([A-Za-z0-9_-]+):\s*(.*)$', line)
        if kv:
            key = kv[1]
            out[key] = scalar(kv[2])
    return out


def set_fields(path, fields):
    """Set top-level frontmatter keys in a page (replace the line, or add it before the closing ---)."""
    text = store.read_text(Path(path), None)
    m = FM.match(text)
    if not m:
        raise VaultError(f'{path} has no frontmatter')
    nl = '\r\n' if '\r\n' in m[0] else '\n'
    lines = m[1].splitlines()
    for k, v in fields.items():
        new = f'{k}: {json.dumps(v, ensure_ascii=False)}'
        for i, line in enumerate(lines):
            if re.match(rf'{re.escape(k)}:(\s|$)', line):
                lines[i] = new
                break
        else:
            lines.append(new)
    write_text(path, '---' + nl + nl.join(lines) + nl + '---' + nl + text[m.end():])


def write_text(path, text):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f'.{os.getpid()}.tmp')
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    store.replace_file(tmp, p)


# ---------- jobs ----------

def jobs(root):
    """Schedulable Routines/ pages (those with an operation field), and problems found in them."""
    out, problems = [], []
    d = Path(root) / 'Routines'
    for p in sorted(d.glob('*.md')) if d.is_dir() else []:
        if p.name in NOT_JOBS:
            continue
        fm = frontmatter(store.read_text(p, None))
        if not fm.get('operation'):
            continue
        job = {'id': f'job:{p.stem}', 'page': f'Routines/{p.name}', 'operation': str(fm['operation']),
               'every': fm.get('every'), 'at': fm.get('at') or [], 'days': fm.get('days') or [],
               'window': fm.get('window'), 'unattended': fm.get('unattended') or 'run',
               'on-missing-source': fm.get('on-missing-source'), 'status': fm.get('status') or 'active',
               'last-run': fm.get('last-run'), 'last-result': fm.get('last-result'),
               'on-holidays': fm.get('on-holidays') or 'skip',
               'added': datetime.fromtimestamp(p.stat().st_mtime).astimezone(ZONE) if ZONE else
               datetime.fromtimestamp(p.stat().st_mtime).astimezone()}
        if isinstance(job['at'], str):
            job['at'] = [job['at']]
        if isinstance(job['days'], str):
            job['days'] = [job['days']]
        errs = []
        if not job['every'] and not job['at']:
            errs.append('needs every or at')
        try:
            if job['every']:
                duration(job['every'])
            if job['window']:
                duration(job['window'])
            if job['last-run']:
                parse_time(job['last-run'])
        except VaultError as e:
            errs.append(str(e))
        errs += [f'"{t}" is not a time like 07:30' for t in job['at'] if not HHMM.fullmatch(str(t))]
        errs += [f'"{x}" is not a day ({", ".join(DAYS)})' for x in job['days'] if str(x).lower()[:3] not in DAYS]
        if job['unattended'] not in ('run', 'propose-only'):
            errs.append('unattended is run or propose-only')
        if job['on-missing-source'] not in (None, 'continue', 'hold'):
            errs.append('on-missing-source is continue or hold')
        if job['on-holidays'] not in ('skip', 'run'):
            errs.append('on-holidays is skip or run')
        if job['status'] not in ('active', 'paused'):
            errs.append('status is active or paused')
        if errs:
            problems += [f'{job["page"]}: {e}' for e in errs]
            job['invalid'] = True
        out.append(job)
    return out, problems


def slot_at(day, hhmm, tz):
    h, m = HHMM.fullmatch(str(hhmm)).groups()
    return datetime(day.year, day.month, day.day, int(h), int(m), tzinfo=tz)


def slots(job, now, forward):
    days = [str(x).lower()[:3] for x in job['days']] or DAYS
    rng = range(0, 9) if forward else range(0, -9, -1)
    for off in rng:
        day = (now + timedelta(days=off)).date()
        if DAYS[day.weekday()] not in days or off_day(job, day):
            continue
        times = sorted(slot_at(day, t, now.tzinfo) for t in job['at'])
        for s in (times if forward else reversed(times)):
            if (forward and s > now) or (not forward and s <= now):
                yield s


def job_state(job, now):
    """{'due': bool, 'since', 'next', 'missed'} for one job at now."""
    if job.get('invalid') or job['status'] != 'active':
        return {'due': False}
    last = parse_time(job['last-run']) if job['last-run'] else None
    if job['at']:
        prev = next(slots(job, now, False), None)
        nxt = next(slots(job, now, True), None)
        st = {'due': False, 'next': iso(nxt) if nxt else None}
        if prev and last is None and job.get('added') and prev < job['added'] <= now:
            prev = None  # a slot before the job was written is never missed or due
        if prev and (last is None or last < prev):
            window = duration(job['window'] or '12h')
            if now - prev <= window:
                st.update(due=True, since=iso(prev))
            else:
                st['missed'] = iso(prev)
        return st
    every = duration(job['every'])
    days = [str(x).lower()[:3] for x in job['days']] or DAYS
    # a job never run counts from when its page was written, so a new every-4-weeks job isn't due at once
    nxt = (last or job.get('added') or now) + every
    due = now >= nxt and DAYS[now.weekday()] in days and not off_day(job, now.date())
    return {'due': due, 'since': iso(nxt) if due else None, 'next': iso(nxt)}


# ---------- triggers ----------

RENDER_DAY = None  # the date --now gives, for Triggers.md's created and updated; None: the real date


def triggers_path(root):
    return Path(root) / 'Routines' / 'Triggers.json'


def load_triggers(root):
    data = store.read_json(triggers_path(root), {'triggers': []})
    if not isinstance(data, dict) or not isinstance(data.get('triggers'), list):
        raise VaultError('Routines/Triggers.json is not {"triggers": [...]}')
    return data['triggers']


def trigger_time(t):
    w = t.get('when') or {}
    if 'at' in w:
        return parse_time(w['at'])
    ev = w.get('event') or {}
    anchor = ev.get('anchor', 'start')
    if anchor not in ('start', 'end') or not ev.get(anchor):
        raise VaultError(f'trigger {t.get("id")}: when.event needs "{anchor}" (anchor is start or end)')
    return parse_time(ev[anchor]) + duration(w.get('offset') or '0m')


def trigger_expires(t):
    if t.get('expires'):
        return parse_time(t['expires'])
    due = trigger_time(t)
    ev = (t.get('when') or {}).get('event')
    if ev and ev.get('anchor', 'start') == 'start' and due <= parse_time(ev['start']):
        return parse_time(ev['start'])
    return due + timedelta(hours=24)


def check_trigger(t):
    if not isinstance(t, dict):
        raise VaultError('a trigger is a JSON object')
    if not str(t.get('operation') or '').strip():
        raise VaultError('a trigger needs an operation')
    w = t.get('when')
    if not isinstance(w, dict) or (('at' in w) == ('event' in w)):
        raise VaultError('when is {"at": <time>} or {"event": {"source", "id", "start", "end"?, "anchor"?}, "offset": "-15m"}')
    if 'event' in w:
        ev = w['event']
        if not isinstance(ev, dict) or not ev.get('id') or not ev.get('start'):
            raise VaultError('when.event needs at least id and start')
    trigger_time(t)
    trigger_expires(t)
    if 'context' in t and not isinstance(t['context'], list):
        raise VaultError('context is a list of page paths')


def change_triggers(root, fn):
    def apply(data):
        data = data if isinstance(data, dict) and isinstance(data.get('triggers'), list) else {'triggers': []}
        fn(data['triggers'])
        return data
    store.update_json(triggers_path(root), apply, default={'triggers': []})
    render(root)


def same_trigger(a, b):
    """Two triggers that would do the same thing: same operation, due time, event and context."""
    ev = lambda t: ((t.get('when') or {}).get('event') or {}).get('id')
    try:
        return (a.get('operation') == b.get('operation') and trigger_time(a) == trigger_time(b)
                and ev(a) == ev(b) and (a.get('context') or []) == (b.get('context') or []))
    except (VaultError, ValueError, TypeError):
        return False


def find_trigger(trs, tid):
    for t in trs:
        if t.get('id') == tid:
            return t
    raise VaultError(f'no trigger "{tid}" in Routines/Triggers.json')


def cell(v):
    return str(v if v is not None else '').replace('|', '\\|').replace('\n', ' ')


def render(root):
    trs = load_triggers(root)
    waiting = sorted((t for t in trs if t.get('status') == 'pending'), key=lambda t: trigger_time(t))
    finished = sorted((t for t in trs if t.get('status') != 'pending'), key=lambda t: t.get('finished') or '', reverse=True)
    page = Path(root) / 'Routines' / 'Triggers.md'
    old = frontmatter(store.read_text(page, None)) if page.is_file() else {}
    today = RENDER_DAY or date.today().isoformat()
    out = ['---', 'type: routine', f'created: {old.get("created") or today}', f'updated: {today}', 'tags: [type/routine, status/active]',
           'aliases: []', 'generated-by: schedule.py', '---', '',
           '# Triggers', '',
           'Generated from `Triggers.json` by `schedule.py render`. Change triggers through `Operation: schedule`, not here.', '',
           '## Waiting', '']
    if waiting:
        out += ['| Due | Operation | Expires | Created by | ID |', '|---|---|---|---|---|']
        out += [f'| {iso(trigger_time(t))} | {cell(t["operation"])} | {iso(trigger_expires(t))} | {cell(t.get("created-by"))} | {cell(t["id"])} |' for t in waiting]
    else:
        out.append('None.')
    out += ['', '## Finished', '']
    if finished:
        out += ['| Finished | Operation | Status | Result | ID |', '|---|---|---|---|---|']
        out += [f'| {cell(t.get("finished"))} | {cell(t["operation"])} | {cell(t.get("status"))} | {cell(t.get("result"))} | {cell(t["id"])} |' for t in finished]
    else:
        out.append('None.')
    write_text(page, '\n'.join(out) + '\n')
    return {'file': 'Routines/Triggers.md', 'waiting': len(waiting), 'finished': len(finished)}


# ---------- watchlists ----------

def watchlists(root, now):
    """Active playlists in Routines/Watchlists.md past their cadence (the session-start reminder's rule)."""
    p = Path(root) / 'Routines' / 'Watchlists.md'
    if not p.is_file():
        return [], []
    due, problems, header = [], [], None
    for line in store.read_text(p, None).splitlines():
        if not line.startswith('|'):
            header = None if not line.strip() else header
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set(''.join(cells)) <= set('-: ') or 'playlist' not in header:
            continue
        row = dict(zip(header, cells))
        if row.get('status', '').lower() != 'active':
            continue
        cad = row.get('cadence', '').lower()
        m = re.fullmatch(r'every (\d+) days?', cad)
        try:
            step = duration(f'{m[1]}d' if m else CADENCE.get(cad, cad))
        except VaultError:
            problems.append(f'Routines/Watchlists.md: "{row.get("playlist")}" has a cadence "{cad}" that isn\'t daily, weekly, every N days or like 3d')
            continue
        last = row.get('last checked', '')
        try:
            last_t = parse_time(last[:10]) if last else None
        except VaultError:
            last_t = None
        if last_t is None or now >= last_t + step:
            due.append({'playlist': row.get('playlist'), 'cadence': cad, 'last-checked': last or None})
    return due, problems


# ---------- what is due ----------

def compute(root, now):
    js, problems = jobs(root)
    due, upcoming, missed, expired = [], [], [], []
    for j in js:
        s = job_state(j, now)
        if s.get('due'):
            due.append({'id': j['id'], 'kind': 'job', 'operation': j['operation'], 'since': s.get('since'),
                        'unattended': j['unattended'], 'on-missing-source': j['on-missing-source'], 'page': j['page']})
        elif s.get('next'):
            upcoming.append({'id': j['id'], 'kind': 'job', 'operation': j['operation'], 'at': s['next']})
        if s.get('missed'):
            missed.append({'id': j['id'], 'operation': j['operation'], 'slot': s['missed']})
    for t in load_triggers(root):
        if t.get('status') != 'pending':
            continue
        tm, ex = trigger_time(t), trigger_expires(t)
        if now >= ex:
            expired.append({'id': t['id'], 'operation': t['operation'], 'expired': iso(ex)})
        elif tm <= now:
            due.append({'id': t['id'], 'kind': 'trigger', 'operation': t['operation'], 'since': iso(tm),
                        'recheck': bool(t.get('recheck')), 'expires': iso(ex), 'context': t.get('context') or []})
        else:
            upcoming.append({'id': t['id'], 'kind': 'trigger', 'operation': t['operation'], 'at': iso(tm)})
    watch = []
    if not any(j['status'] == 'active' and j['operation'].split()[0] == 'check-watchlist' for j in js):
        watch, wp = watchlists(root, now)
        problems += wp
    due.sort(key=lambda d: d.get('since') or '')
    upcoming.sort(key=lambda d: d['at'])
    return {'now': iso(now), 'due': due, 'watchlists-due': watch, 'upcoming': upcoming[:10],
            'missed': missed, 'expired': expired, 'problems': problems}


def pending_items(root):
    p = Path(root) / 'Routines' / 'Pending.md'
    if not p.is_file():
        return 0
    n = 0
    for line in store.read_text(p, None).splitlines():
        if line.startswith('## Handled'):
            break
        n += line.startswith('### ')
    return n


def cmd_list(root, now):
    js, problems = jobs(root)
    trs = load_triggers(root)
    return {'jobs': [dict(j, added=iso(j['added']), **{k: v for k, v in job_state(j, now).items() if k != 'due'},
                          due=job_state(j, now).get('due', False)) for j in js],
            'triggers-waiting': [t for t in trs if t.get('status') == 'pending'],
            'triggers-finished': sum(1 for t in trs if t.get('status') != 'pending'),
            'pending-items': pending_items(root), 'problems': problems}


# ---------- changes ----------

def cmd_add(root, fw, now, t):
    check_trigger(t)
    t = dict(t)
    t.setdefault('created-by', 'user')
    t.update({'id': f't-{now.strftime("%Y%m%d-%H%M")}-{os.urandom(2).hex()}', 'created': iso(now), 'status': 'pending'})
    same = []

    def add(trs):
        same.extend(x for x in trs if x.get('status') == 'pending' and same_trigger(x, t))
        if not same:
            trs.append(t)
    change_triggers(root, add)
    if same:
        t = same[0]
    out = {'id': t['id'], 'due': iso(trigger_time(t)), 'expires': iso(trigger_expires(t))}
    if same:
        out['existing'] = True
    rem = clock_reminder_needed(root, fw, now)
    if rem:
        shown = (store.read_json(state_path(root), default={}) or {}).get('reminder-shown')
        if shown and now - parse_time(shown) < timedelta(days=1):
            out['reminder-note'] = 'no clock is set yet; schedule.py reminder gives the command (shown in full once a day)'
        else:
            out['reminder'] = rem
            record_state(root, lambda d: d.update({'reminder-shown': iso(now)}))
    return out


def cmd_update(root, tid, patch):
    if not isinstance(patch, dict) or not patch or set(patch) - PATCHABLE:
        raise VaultError(f'update-trigger reads a JSON object with any of: {", ".join(sorted(PATCHABLE))}')
    result = {}

    def fn(trs):
        t = find_trigger(trs, tid)
        if t.get('status') != 'pending':
            raise VaultError(f'trigger {tid} is {t.get("status")}, not waiting')
        new = dict(t, **patch)
        check_trigger(new)
        t.update(patch)
        result.update(id=tid, due=iso(trigger_time(t)), expires=iso(trigger_expires(t)))
    change_triggers(root, fn)
    return result


def finish_trigger(root, now, tid, status, result):
    def fn(trs):
        t = find_trigger(trs, tid)
        if t.get('status') != 'pending':
            raise VaultError(f'trigger {tid} already {t.get("status")}; not recorded again')
        t.update({'status': status, 'result': result or status, 'finished': iso(now)})
    change_triggers(root, fn)
    return {'id': tid, 'status': status, 'finished': iso(now)}


def cmd_done(root, now, tid, status, result, force):
    if tid.startswith('job:'):
        if status not in JOB_STATUSES:
            raise VaultError(f'a job run is recorded as {", ".join(JOB_STATUSES)}')
        js, _ = jobs(root)
        job = next((j for j in js if j['id'] == tid), None)
        if job is None:
            raise VaultError(f'no scheduled Routines/ page for {tid}')
        if not force and not job_state(job, now).get('due'):
            raise VaultError(f'{tid} is not due (last run {job["last-run"]}); not recorded again')
        text = result or status
        set_fields(Path(root) / job['page'], {'last-run': iso(now), 'last-result': text if status == 'done' else f'{status}: {text}'})
        return {'id': tid, 'status': status, 'last-run': iso(now)}
    if status not in TRIGGER_STATUSES:
        raise VaultError(f'a trigger is recorded as {", ".join(TRIGGER_STATUSES)}')
    return finish_trigger(root, now, tid, status, result)


def cmd_prune(root, fw, now):
    keep = timedelta(days=settings(root, fw)['keep-finished-days'])
    out = {'expired': [], 'removed': []}

    def fn(trs):
        for t in trs:
            if t.get('status') == 'pending' and now >= trigger_expires(t):
                t.update({'status': 'expired', 'result': 'expired before it ran', 'finished': iso(now)})
                out['expired'].append(t['id'])
        for t in list(trs):
            if t.get('status') != 'pending' and t.get('finished') and now - parse_time(t['finished']) > keep:
                trs.remove(t)
                out['removed'].append(t['id'])
    if triggers_path(root).is_file():
        change_triggers(root, fn)
    return out


# ---------- lock, state, tick ----------

def lock_path(root):
    return Path(root) / '_2b' / 'run-due.lock'


def lock_take(root, owner, stale, now):
    p = lock_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    info = {'machine': machine(), 'owner': owner, 'since': iso(now)}
    for _ in range(2):
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, json.dumps(info).encode())
            os.close(fd)
            return dict(info, taken=True)
        except FileExistsError:
            cur = lock_info(p)
            since = cur.get('since-time')
            if since is None or now - since > stale:
                p.unlink(missing_ok=True)
                continue
            cur.pop('since-time', None)
            return {'taken': False, 'held-by': cur}
    return {'taken': False}


def lock_info(p):
    try:
        cur = json.loads(store.read_text(p, None))
        cur['since-time'] = parse_time(cur['since'])
    except (OSError, ValueError, KeyError, VaultError):
        cur = {}
        try:
            cur['since-time'] = datetime.fromtimestamp(p.stat().st_mtime).astimezone()
        except OSError:
            pass
    return cur


def lock_release(root, owner, force):
    p = lock_path(root)
    if not p.exists():
        return {'released': False, 'note': 'no lock held'}
    cur = lock_info(p)
    if not force and cur.get('owner') != owner:
        raise VaultError(f'the lock is held by {cur.get("owner")} on {cur.get("machine")}; release with that owner or --force')
    p.unlink(missing_ok=True)
    return {'released': True}


def state_path(root):
    return Path(root) / '_2b' / 'schedule-state.json'


def record_state(root, fn):
    def apply(data):
        data = data if isinstance(data, dict) else {}
        data.setdefault('machines', {})
        fn(data)
        return data
    return store.update_json(state_path(root), apply, default={})


def last_tick(root, names=None):
    """The most recent tick (time, machine) among names (all machines when None)."""
    data = store.read_json(state_path(root), {}) or {}
    best = None
    for name, m in (data.get('machines') or {}).items():
        if names is not None and name not in names:
            continue
        if m.get('last-tick'):
            t = parse_time(m['last-tick'])
            if best is None or t > best[0]:
                best = (t, name)
    return best


def agent_argv(template, prompt):
    if os.name == 'nt':
        q = subprocess.list2cmdline([prompt])
        return (template.replace('{prompt}', q) if '{prompt}' in template else f'{template} {q}'), True
    q = shlex.quote(prompt)
    cmd = template.replace('{prompt}', q) if '{prompt}' in template else f'{template} {q}'
    return shlex.split(cmd), False


def cmd_tick(root, fw, now):
    st = settings(root, fw)
    me = machine()
    interval = timedelta(minutes=st['interval'])
    data = store.read_json(state_path(root), {}) or {}
    record_state(root, lambda d: d['machines'].setdefault(me, {}).update({'last-tick': iso(now)}))
    out = {'machine': me, 'ran': False}
    if st['clock'] != 'scheduler':
        out['note'] = 'clock is manual in _2b/config/schedule.json; set it to scheduler (Operation: config schedule clock scheduler) so the reminders stop'
    machines = st['machines']
    if machines and me not in machines:
        return dict(out, reason=f'{me} is not in the machines list')
    for other in machines[:machines.index(me)] if machines else []:
        t = ((data.get('machines') or {}).get(other) or {}).get('last-tick')
        if t and now - parse_time(t) < 2 * interval:
            return dict(out, reason=f'standing by: {other} is higher on the machines list and ticked at {t}')
    cmd_prune(root, fw, now)
    d = compute(root, now)
    ids = [x['id'] for x in d['due']] + [f'watchlist:{w["playlist"]}' for w in d['watchlists-due']]
    if not ids:
        return dict(out, reason='nothing due')
    out['due'] = ids
    if not st['agent-command']:
        return dict(out, reason='no agent-command set; run Operation: run-due by hand or set one with Operation: schedule setup')
    owner = f'tick:{me}:{os.getpid()}'
    lk = lock_take(root, owner, timedelta(minutes=st['lock-stale-minutes']), now)
    if not lk.get('taken'):
        return dict(out, reason='a run is in progress', **{'held-by': lk.get('held-by')})
    started = datetime.now().astimezone()
    try:
        argv, shell = agent_argv(st['agent-command'], 'Operation: run-due from-tick')
        try:
            r = subprocess.run(argv, cwd=root, shell=shell, timeout=st['lock-stale-minutes'] * 60,
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            code = r.returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
        except OSError as e:
            code = f'could not start: {e}'
    finally:
        lock_release(root, owner, True)
    run = {'machine': me, 'started': iso(started), 'finished': iso(datetime.now().astimezone()), 'exit': code}
    record_state(root, lambda d: d.update({'last-run-due': run}))
    return dict(out, ran=True, exit=code)


# ---------- reminder and check ----------

def python_command(root):
    h = store.read_json(Path(root) / '_2b' / 'health.json', {}) or {}
    cmd = ((h.get('machines') or {}).get(machine()) or {}).get('python-command')
    return cmd or ('python' if os.name == 'nt' else 'python3')


def cmd_reminder(root, fw, now):
    st = settings(root, fw)
    n, py = st['interval'], python_command(root)
    script = Path(root) / '_2b' / 'framework' / 'core' / 'scripts' / 'schedule.py'
    system = platform.system()
    if system == 'Windows':
        tick = f'{py} -E -P "{script}" tick --vault "{root}"'
        inner = tick.replace('"', '\\"')
        example = {'scheduler': 'Windows Task Scheduler',
                   'command': f'schtasks /Create /TN "2b run-due {Path(root).name}" /SC MINUTE /MO {n} /TR "{inner}"'}
    else:
        tick = f"{py} -E -P '{script}' tick --vault '{root}'"
        if system == 'Darwin':
            example = {'scheduler': 'launchd (~/Library/LaunchAgents/<name>.plist)', 'command':
                       '<plist version="1.0"><dict><key>Label</key><string>2b.run-due</string>'
                       '<key>ProgramArguments</key><array>' + ''.join(f'<string>{a}</string>' for a in [*py.split(), '-E', '-P', str(script), 'tick', '--vault', str(root)]) +
                       f'</array><key>StartInterval</key><integer>{n * 60}</integer></dict></plist>'}
        else:
            spec = f'*/{n} * * * *' if n < 60 else ('0 * * * *' if n == 60 else f'0 */{max(1, n // 60)} * * *')
            example = {'scheduler': 'cron (crontab -e)', 'command': f'{spec} {tick}'}
    missed = overdue(root, st, now)
    text = [f'Scheduled jobs and triggers run only when something calls this command every {n} minutes on this machine ({machine()}):',
            f'  {tick}',
            f'For example, with {example["scheduler"]}:', f'  {example["command"]}',
            'An agent\'s own scheduled task can run the same command instead, if it runs on this machine while the vault is reachable.',
            'Then set the clock: Operation: config schedule clock scheduler.']
    if not st['agent-command']:
        text.append('Set the agent command tick starts when something is due: Operation: schedule setup.')
    if missed:
        text.append('Missed while nothing called it: ' + ', '.join(f'{m["operation"]} (due {m["since"]})' for m in missed) + '.')
    return {'machine': machine(), 'interval': n, 'command': tick, 'example': example,
            'agent-command': st['agent-command'] or None, 'missed': missed, 'text': '\n'.join(text)}


def overdue(root, st, now):
    """Entries due for longer than twice the interval, or missed slots."""
    d = compute(root, now)
    limit = 2 * timedelta(minutes=st['interval'])
    out = [{'id': x['id'], 'operation': x['operation'], 'since': x['since']} for x in d['due']
           if x.get('since') and now - parse_time(x['since']) > limit]
    out += [{'id': m['id'], 'operation': m['operation'], 'since': m['slot']} for m in d['missed']]
    return out


def clock_reminder_needed(root, fw, now):
    st = settings(root, fw)
    lt = last_tick(root)
    if st['clock'] != 'scheduler' or lt is None or now - lt[0] > 2 * timedelta(minutes=st['interval']):
        return cmd_reminder(root, fw, now)['text']
    return None


def cmd_check(root, fw, now):
    problems = []
    schema = config.load_schema(fw, NAME)
    st = settings(root, fw)
    problems += [f'_2b/config/schedule.json: {e}' for e in config.validate(st, schema)]
    problems += [f'_2b/config/schedule.json: {e}' for e in set_holidays(root, fw)]
    try:
        d = compute(root, now)
    except VaultError as e:
        return {'ok': False, 'problems': problems + [str(e)], 'reminder': None}
    problems += d['problems']
    js, _ = jobs(root)
    has_work = any(j['status'] == 'active' for j in js) or any(t.get('status') == 'pending' for t in load_triggers(root))
    limit = 2 * timedelta(minutes=st['interval'])
    lt = last_tick(root, st['machines'] or None)
    clock_ok = st['clock'] == 'scheduler' and lt is not None and now - lt[0] <= limit
    if has_work and st['clock'] != 'scheduler':
        problems.append('no clock set: scheduled jobs and triggers run only when Operation: run-due is run by hand')
    elif st['clock'] == 'scheduler' and not clock_ok:
        problems.append(f'the clock hasn\'t ticked within {2 * st["interval"]} minutes' + (f' (last: {iso(lt[0])} on {lt[1]})' if lt else ' (never seen)'))
    if st['clock'] == 'scheduler' and not st['agent-command']:
        problems.append('clock is scheduler but agent-command is empty, so tick starts nothing')
    if clock_ok:
        problems += [f'{o["operation"]} overdue since {o["since"]}' for o in overdue(root, st, now)]
    p = lock_path(root)
    if p.exists():
        info = lock_info(p)
        if info.get('since-time') and now - info['since-time'] > timedelta(minutes=st['lock-stale-minutes']):
            problems.append(f'the run lock has been held since {iso(info["since-time"])} by {info.get("owner")}; the next run will clear it')
    need = has_work and not clock_ok
    return {'ok': not problems, 'problems': problems, 'pending-items': pending_items(root),
            'last-tick': {'time': iso(lt[0]), 'machine': lt[1]} if lt else None,
            'reminder': cmd_reminder(root, fw, now)['text'] if need else None}


# ---------- main ----------

COMMANDS = ('due', 'list', 'add-trigger', 'update-trigger', 'drop-trigger', 'done', 'prune', 'render', 'lock', 'tick', 'reminder', 'check')


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in COMMANDS:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    try:
        root = root_from_args(rest)
        fw = framework_dir(root, option(rest, '--framework'))
        set_zone(root, fw)
        set_holidays(root, fw)
        now = now_from(rest)
        global RENDER_DAY
        RENDER_DAY = now.date().isoformat() if option(rest, '--now') else None
        pos = positional([a for a in rest if a not in FLAG_ARGS])
        force = '--force' in rest
        if cmd == 'due':
            emit(compute(root, now))
        if cmd == 'list':
            emit(cmd_list(root, now))
        if cmd == 'add-trigger':
            emit(cmd_add(root, fw, now, json.loads(sys.stdin.read() or 'null')))
        if cmd == 'update-trigger' and len(pos) == 1:
            emit(cmd_update(root, pos[0], json.loads(sys.stdin.read() or 'null')))
        if cmd == 'drop-trigger' and len(pos) == 1:
            emit(finish_trigger(root, now, pos[0], 'dropped', option(rest, '--reason')))
        if cmd == 'done' and len(pos) == 1:
            emit(cmd_done(root, now, pos[0], option(rest, '--status', 'done'), option(rest, '--result'), force))
        if cmd == 'prune':
            emit(cmd_prune(root, fw, now))
        if cmd == 'render':
            emit(render(root))
        if cmd == 'lock' and pos in (['take'], ['release']):
            owner = option(rest, '--owner', f'on-demand:{machine()}')
            if pos[0] == 'take':
                out = lock_take(root, owner, timedelta(minutes=settings(root, fw)['lock-stale-minutes']), now)
                emit(out, 0 if out.get('taken') else 1)
            emit(lock_release(root, owner, force))
        if cmd == 'tick':
            emit(cmd_tick(root, fw, now))
        if cmd == 'reminder':
            emit(cmd_reminder(root, fw, now))
        if cmd == 'check':
            out = cmd_check(root, fw, now)
            emit(out, 0 if out['ok'] else 1)
        sys.exit(__doc__)
    except (VaultError, ValueError, store.LockTimeout, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
