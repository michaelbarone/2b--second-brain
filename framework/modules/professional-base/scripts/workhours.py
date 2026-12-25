"""Working hours: which timezone and hours apply to a person, working time between two moments, and times shown both ways.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/professional-base/scripts/workhours.py <command> --vault <root>

effective <page>              the timezone, days and hours in force for a person, and where each came from
                              (the person's page, a role, the organization, or the built-in default)
elapsed <page> <from> <to>    working time between two ISO date-times, counting only the person's working hours
                              and skipping holidays and their time-off
show <page> <time>            an ISO date-time in the user's timezone, with the person's local time beside it
                              when it differs, e.g. "10:00 PST (13:00 for them)"

A date-time without an offset is in the user's timezone. Working hours are written like "mon-fri 09:00-17:00" or
"mon,tue,thu 08:00-16:00". Settings: _2b/config/professional-base.json (organization, roles).
Named timezones need the system timezone database or the tzdata package; without either a named timezone
falls back to the user's, with a warning. Output is JSON on stdout. Exit codes: 0 done, 1 error.
"""
import json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date, datetime, time, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import people  # noqa: E402
from people import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

DAYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
DEFAULT_HOURS = 'mon-fri 09:00-17:00'
warnings = []


def zone(name):
    """A tzinfo for an IANA name; None or '' is this computer's local zone."""
    if not name:
        return datetime.now().astimezone().tzinfo
    try:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        try:
            return ZoneInfo(name)
        except (ZoneInfoNotFoundError, ValueError):
            pass
    except ImportError:
        pass
    warnings.append(f'timezone "{name}" is not known on this computer (install the tzdata package); using local time')
    return datetime.now().astimezone().tzinfo


def parse_hours(s):
    """(set of weekday numbers, start time, end time) from 'mon-fri 09:00-17:00'."""
    m = re.fullmatch(r'\s*([a-z,\-\s]+?)\s+(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*', str(s).lower())
    if not m:
        raise VaultError(f'working hours "{s}" are not like mon-fri 09:00-17:00')
    days = set()
    for part in m[1].replace(' ', '').split(','):
        if '-' in part:
            a, b = part.split('-', 1)
            if a not in DAYS or b not in DAYS:
                raise VaultError(f'unknown day in "{s}"')
            i, j = DAYS.index(a), DAYS.index(b)
            days.update(range(i, j + 1) if i <= j else [*range(i, 7), *range(0, j + 1)])
        elif part in DAYS:
            days.add(DAYS.index(part))
        else:
            raise VaultError(f'unknown day "{part}" in "{s}"')
    start, end = time(int(m[2]), int(m[3])), time(int(m[4]), int(m[5]))
    if end <= start:
        raise VaultError(f'working hours "{s}" must end after they start, on the same day')
    return days, start, end


def parse_off(ranges):
    out = []
    for r in people.as_list(ranges):
        a, _, b = str(r).partition('..')
        try:
            out.append((date.fromisoformat(a.strip()), date.fromisoformat((b or a).strip())))
        except ValueError:
            warnings.append(f'time-off "{r}" is not a date or YYYY-MM-DD..YYYY-MM-DD range; ignored')
    return out


def effective(root, fw, page):
    ppl = people.people(root)
    name = people.link_name(page)
    if name not in ppl:
        raise VaultError(f'no person page Contacts/{name}.md')
    fm = ppl[name]['fm']
    cfg, _ = people.settings(root, fw)
    org = cfg['organization']
    roles = {r['id']: r for r in cfg['roles']}
    mine = [roles[r] for r in people.as_list(fm.get('roles')) if r in roles]

    def pick(field, org_value, default):
        if fm.get(field):
            return fm[field], 'person'
        for r in mine:
            if r.get(field):
                return r[field], f'role {r["id"]}'
        if org_value:
            return org_value, 'organization'
        return default, 'default'
    tz, tz_from = pick('timezone', org.get('timezone') or org.get('user-timezone'), '')
    hours, hours_from = pick('working-hours', org.get('working-hours'), DEFAULT_HOURS)
    holidays = set()
    for d in org.get('holidays') or []:
        try:
            holidays.add(date.fromisoformat(d))
        except ValueError:
            warnings.append(f'holiday "{d}" is not a YYYY-MM-DD date; ignored')
    return {'page': name, 'timezone': tz or 'local', 'timezone-from': tz_from, 'working-hours': hours,
            'working-hours-from': hours_from, 'holidays': sorted(holidays), 'time-off': parse_off(fm.get('time-off')),
            'user-timezone': user_timezone(ppl, org)}


def user_timezone(ppl, org):
    """The user's timezone: their own page's (self: true), else organization.user-timezone, else this computer's ('')."""
    for rec in ppl.values():
        if str(rec['fm'].get('self')).lower() == 'true' and rec['fm'].get('timezone'):
            return str(rec['fm']['timezone'])
    return org.get('user-timezone') or ''


def moment(s, user_tz):
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=user_tz)


def elapsed(eff, start, end):
    """Working minutes between two aware datetimes for the person described by eff."""
    tz = zone(eff['timezone'] if eff['timezone'] != 'local' else '')
    days, h0, h1 = parse_hours(eff['working-hours'])
    a, b = start.astimezone(tz), end.astimezone(tz)
    if b <= a:
        return 0
    total, d = 0, a.date()
    while d <= b.date():
        off = d in eff['holidays'] or any(x <= d <= y for x, y in eff['time-off'])
        if d.weekday() in days and not off:
            ws = datetime.combine(d, h0, tz)
            we = datetime.combine(d, h1, tz)
            lo, hi = max(a, ws), min(b, we)
            if hi > lo:
                total += int((hi - lo).total_seconds() // 60)
        d += timedelta(days=1)
    return total


def show(eff, t):
    user = zone(eff['user-timezone'])
    them = zone(eff['timezone'] if eff['timezone'] != 'local' else eff['user-timezone'])
    u, p = t.astimezone(user), t.astimezone(them)
    text = f'{u:%H:%M} {u.tzname()}'
    if u.utcoffset() != p.utcoffset():
        text += f' ({p:%H:%M} for them' + (', next day' if p.date() > u.date() else ', previous day' if p.date() < u.date() else '') + ')'
    return {'text': text, 'user': u.isoformat(), 'them': p.isoformat()}


def emit(obj, code=0):
    if warnings:
        obj['warnings'] = warnings
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if not argv or argv[0] not in ('effective', 'elapsed', 'show'):
        sys.exit(__doc__)
    try:
        args = argv[1:]
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or people.FW_DEFAULT)
        pos = people.positional_args(args)
        need = {'effective': 1, 'elapsed': 3, 'show': 2}[argv[0]]
        if len(pos) != need:
            raise VaultError(f'{argv[0]} needs {need} argument(s); see the usage')
        eff = effective(root, fw, pos[0])
        parse_hours(eff['working-hours'])
        user = zone(eff['user-timezone'])
        if argv[0] == 'effective':
            emit(eff)
        if argv[0] == 'elapsed':
            mins = elapsed(eff, moment(pos[1], user), moment(pos[2], user))
            emit({'page': eff['page'], 'minutes': mins, 'hours': round(mins / 60, 2),
                  'timezone': eff['timezone'], 'working-hours': eff['working-hours']})
        emit(dict(show(eff, moment(pos[1], user)), page=eff['page']))
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
