"""Meeting Cadence: the day's plan, occurrences with carried items, the topic check, goal trackers, section maps,
the work review, briefings, the run log, ceremony topics and project closing.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/meeting-cadence/scripts/cadence.py <command> --vault <root>

plan --calendar <file> [--date D | --next-week | --week-of D] [--series K] [--now D]
                         which series meet (calendar events as a JSON list: title, start, end, event-id,
                         recurring-id, attendees, kind: holiday|out-of-office for days off; times without a UTC
                         offset are in the user's timezone): occurrence name, window, last wrapped, sub-meeting,
                         trigger times, and the days off (no meetings prepped on them); --week-of: the week
                         holding D; a skipped unmatched meeting says whether to offer it (ask, from library.py offered);
                         --now: the date taken as today; attendees-without-page covers series meetings only
occurrence --series K --date D [--dump <doc>] [--checked <export>] [--out <file>] [--dry-run]
                         the new occurrence's outline with goal blocks and open items carried, where to insert it,
                         the sections the agent may write; a missing year section comes first; a local record
                         that doesn't exist yet is created (--dry-run: nothing is created, would-create-record);
                         a series with record platform none is refused
carry --series K --date D --dump <doc> [--checked <export>] [--decisions <file> --next D | --missed --next D] [--out <file>]
                         the open topics of occurrence D to sort; with decisions, the next occurrence's topic lines.
                         <decisions>: [{"n": N, "outcome": "covered" | "partly" | "not", "text": T (partly: the
                         reworded remainder)}]
goals --series K --dump <doc> [--year Y] [--checked <export>] [--out <file>]
                         the goal tracker table rebuilt from the year's occurrences, each goal's criteria and flags
goal-apply --series K --date D --dump <doc> --file <updates> [--checked <export>] [--out <file>]
                         occurrence D's Goals section with approved goal-update proposals applied. <updates>: one
                         update or a list: {"goal": "G2" | "new", "text": T, "status": S (Not started, On track, At
                         risk, Blocked, Done or Dropped), "target": D,
                         "progress": [T], "criteria": [T] (a new goal's), "criteria-done": [T],
                         "criteria-change": [{"from": T, "to": T, "why": T}]} (a Wrap Review entry's change works too)
focus (--series K --dump <doc> [--year Y] | --page P) [--file <changes> --date D] [--out <file>]
                         a report's focus responsibilities on the record's year section (a 1:1 the user leads), or
                         on a contact page (the user's own, or a 1:1 the other person leads); with --file, approved
                         focus-update changes applied, each with its why; a missing section comes back to insert.
                         <changes>: {"changes": [{"action": "add"|"change"|"drop", "id": "F2", "text": T,
                         "role": R, "item": "C3", "often": T, "why": T}]} (add takes text, or a role and item)
uncarry --series K --date D --dump <doc> [--checked <export>] [--out <file>]
                         occurrence D's sections without carried lines already ticked where they came from
messages --series K --file <drafts> [--send base | --send 1,3]
                         reminder message drafts numbered and capped (messages.mode reminders); the texts to send
links --series K --file <file> [--out <file>]
                         work-item keys in the text linked, for the projects in work-review.link-projects
section-map propose|save|check --series K --dump <doc> [--map <file>]
                         whose each section is in a document the other person leads; check refuses a changed layout
work-review --series K --items <file> [--since D] [--scope T] [--out <file>]
                         the work review header line and table from tracker results, with priority codes and flags
briefing save|show --series K --date D [--file <file>] [--changed <file>]
run record --series K --kind prep|check|wrap --occurrence D [--held D] [--meetings M,..] [--note T] [--now T]
         | run last --series K   (--held: the date the meeting was held; the plan's last-held uses it)
topics add --file F | event --id T --kind K [--note T] [--date D] | action --id T --owner O --text X [--due D]
       | action-set --id T --n N --status S | status --id T --to S | list [--status S]   (each with --series K)
project close --series K  the closing checklist for a project and every series it holds
guide [--out <file>]      the 1:1 agent guide text and its version, for shared_doc.py guide
review add --file F | list [--all] | decide [--approve N,..] [--dismiss N,..] [--done N,..] | clean [--file F]
       | clear [--all --yes] | archive --ids N,..
                         Wrap Review: proposals from wraps waiting for the user, in Work/Cadence/Wrap Review.md.
                         add: one proposal or a list: {"kind": K, "series": K, "meeting": M, "citation": T,
                         "date": D, "change": {"text": T, "target": T?, ...}, "why": T (the evidence, cited),
                         "visibility": V?}; K is tracker-item, record-update, goal-update (change as goal-apply's
                         update), carried-topic, thread-note, message-draft, audience-preference, ceremony-topic,
                         follow-up, person-note or focus-update (change.changes as focus --file)
check                     settings, library series, people, metrics, section maps and an empty schedule
                          timezone (for health)

<doc> is what shared_doc.py reads: a Google Docs or Confluence dump, or a local .md page in the vault.
<export> shows tick state the read doesn't (Google Docs: the markdown export, "- [x] text" under each occurrence).
Any command takes --now D: the date pages it writes are created and updated on (tests, catching up).
Settings: _2b/config/meeting-cadence.json. See modules/meeting-cadence/module.md. Output is JSON on stdout.
Exit codes: 0 done, 1 error or problems found, 2 usage.
"""
import hashlib, json, re, sys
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

NAME = 'meeting-cadence'
TYPES = ('1on1-user-leads', '1on1-other-leads', 'standing-group', 'project', 'ceremony')
FLAGS = {'--next-week', '--missed', '--all', '--yes'}
REVIEW_KINDS = ('tracker-item', 'record-update', 'goal-update', 'carried-topic', 'thread-note', 'message-draft',
                'audience-preference', 'ceremony-topic', 'follow-up', 'person-note', 'focus-update')
GUIDE_VERSION = 2
DONE = re.compile(r'^\s*(\[x\]|\u2705|\u2611|\u2714|~~|done:|done\b)', re.I)
CHECKBOX = re.compile(r'^\s*\[[ xX]\]\s+')
GOAL_STATUSES = ('Not started', 'On track', 'At risk', 'Blocked', 'Done', 'Dropped')
FINISHED = ('done', 'dropped', 'closed')
GOAL_HEAD = re.compile(r'^(?:current\s+|new\s+)?goal(?:\s+(G\d+))?\s*:\s*(.*)$', re.I)
LABEL_CRIT = re.compile(r'^success criteria\s*:?\s*$', re.I)
LABEL_PROG = re.compile(r'^progress(?: this week)?\s*:?\s*$', re.I)
META = re.compile(r'^(?:set|target|status)\s*:', re.I)
DONE_WEEK = re.compile(r'\s*\(done week of [^()]*\)\s*$')
CHANGED = '\u21ba'
MET = '\u2705'
PLACEHOLDER = '(set a new goal together)'
# a line that only says there's nothing ("None", "N/A", "No blockers"), never carried as an open item
NOTHING = re.compile(r'^(?:none|n/?a|nothing|no blockers?|-+)\.?(?:\s*\((?:from|carried from) [^)]*\))*$', re.I)
NAMED_TOPICS = re.compile(r"^(.+?)['\u2019]s topics$", re.I)
STALE_OCCURRENCES = 3
BLOCKED = re.compile(r'block|on hold|waiting', re.I)
REMINDER_SOURCES = ('asked', 'their-action')
NAMES = (None, None)  # (the other person's first name, the user's), set per series by series_of
GOAL = re.compile(r'^(G\d+)\s+(.*?)\s*(?:\(([^()]*:[^()]*)\))?\s*$')
CARRIED = re.compile(r'\s*\((?:carried|follow-up) from (\d{4}-\d\d-\d\d)\)')
OCC = re.compile(r'^(?:Week of )?(\d{4}-\d\d-\d\d)\b')
YEAR = re.compile(r'^\d{4}$')

# Record templates (modules/meeting-cadence/templates.md describes them). carry: source -> (target, mode)
TEMPLATES = {
    '1on1': {'year': True, 'sections': ['Their topics', 'My topics', 'Goals', 'Action items', 'Notes'],
             'owned': ['My topics', 'Goals', 'Action items', 'Notes', 'Work review'], 'topics': ['Their topics', 'My topics'],
             'carry': {'Goals': ('Goals', 'goal-blocks'), 'Action items': ('Action items', 'open')}, 'checkbox': ('Action items',)},
    '1on1-own-doc': {'year': True, 'sections': ['Their topics', 'My topics', 'Support needed', 'Feedback requested', 'Goals',
                                                'Action items', 'Notes'],
                     'owned': ['My topics', 'Support needed', 'Feedback requested', 'Goals', 'Action items', 'Notes'],
                     'topics': ['Their topics', 'My topics'],
                     'carry': {'Goals': ('Goals', 'goal-blocks'), 'Action items': ('Action items', 'open')},
                     'checkbox': ('Action items',)},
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
TEMPLATES['custom'] = {'year': False, 'sections': ['<agenda>', 'Action items'], 'owned': ['<agenda>', 'Action items'], 'topics': [],
                       'carry': {'Action items': ('Action items', 'open')}, 'checkbox': ('Action items',)}
RETRO_DEFAULT = ['Continue', 'Stop', 'Puzzle']
CUSTOM_DEFAULT = ['Topics']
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
How it's laid out: a section per year, newest first, each with a Goal tracker, sometimes Focus responsibilities, and then one section per occurrence (Week of <Monday>, or a date), newest first; this guide is last.
Which occurrence: use the one for the coming 1:1, or the one just held when asked about it afterwards. Never create an occurrence; if it isn't there yet, tell them it isn't there yet.
What your agent may update, only when you ask: your topics (the topics section with your name); goal progress, status and new goal blocks; ticking a success criterion that's been met; your own action items (tick them, never delete them); notes, each starting "\U0001f916 From <your name>'s agent (before or after the 1:1, <date>): ".
Goals use this block: "Goal G<n>: <one sentence>", then "Set: <date> \u00b7 Target: <date> \u00b7 Status: <Not started, On track, At risk, Blocked, Done or Dropped>", then "Success criteria:" with one checkbox per criterion, then "Progress this week:" with bullets. Success criteria are agreed in the 1:1: your agent never adds, rewords or removes one. Leave lines starting \u2705 (met) or \u21ba (changed in a 1:1) as they are.
Mark something finished by ticking its checkbox, not by typing [x].
Never changed by your agent: the other topics section, the Work review, the Goal tracker, Focus responsibilities (agreed in the 1:1), sections and headings, this guide, generated markers ("(carried from ...)", "(follow-up from ...)", "(from post-meeting notes ...)", the overlap number emoji), past occurrences except ticking an item, and anyone else's lines.
What doesn't belong in this document: secrets and credentials, customer personal data, private messages, other people's private details, anything you weren't asked to add.
How to change it: read the document fresh before writing and retry if it changed meanwhile, insert rather than replace, show the exact text before writing, and say afterwards what changed, with a link.
Useful requests: "prep my topics for the 1:1", "update my goal progress", "what do I owe?", "after the 1:1: tick what's done and add my action items"."""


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


TODAY = None  # the date --now gives, for pages' created and updated dates; None: the real date


def now_date():
    return TODAY or date.today()


ZONE = None  # the user's timezone (core scheduling's timezone setting), set in main; None: this computer's


def sched_settings(root, fw):
    """Core scheduling's settings (timezone, holidays), or {} when they can't be read."""
    try:
        return config.merge(config.defaults(config.load_schema(fw, 'schedule')),
                            config.overrides_of(store.read_json(config.config_file(root, 'schedule'), default=None)))
    except Exception:
        return {}


def user_zone_name(root, fw):
    """The user's timezone when the schedule has none yet: their own contact page, then organization.user-timezone."""
    try:
        base, _ = roles_mod(fw)
        for rec in base.people(root).values():
            if str(rec['fm'].get('self')).lower() == 'true' and rec['fm'].get('timezone'):
                return str(rec['fm']['timezone']).strip()
        data = store.read_json(config.config_file(root, 'professional-base'), default=None) or {}
        return str(((config.overrides_of(data) or {}).get('organization') or {}).get('user-timezone') or '').strip()
    except Exception:
        return ''


def set_zone(root, fw):
    global ZONE
    try:
        name = (sched_settings(root, fw).get('timezone') or '').strip() or user_zone_name(root, fw)
        if name:
            from zoneinfo import ZoneInfo
            ZONE = ZoneInfo(name)
    except Exception:
        ZONE = None


def stamp_now():
    """Now with its UTC offset, in the user's timezone."""
    return (datetime.now(ZONE) if ZONE else datetime.now().astimezone()).isoformat(timespec='minutes')


def when(s):
    """An ISO date-time; one without an offset is read in the user's timezone."""
    try:
        t = datetime.fromisoformat(str(s))
    except ValueError:
        raise VaultError(f'not a date and time: {s}')
    if t.tzinfo:
        return t
    return t.replace(tzinfo=ZONE) if ZONE else t.astimezone()


def load_json_file(path):
    p = Path(path or '')
    if not p.is_file():
        raise VaultError(f'{path} is a folder, not a file' if Path(path).is_dir() else f'no file {path}')
    try:
        return json.loads(store.read_text(p, None))
    except ValueError as e:
        raise VaultError(f'{path} is not JSON: {e}')


def write_out(path, lines):
    if path:
        store.write_text(Path(path), '\n'.join(lines) + '\n')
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
    global NAMES
    NAMES = topic_names(root, fw, lib, entry)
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
            name = entry.get('kind') if entry.get('kind') in TEMPLATES else 'retro'  # standup, planning, custom ...
        else:
            return None, None
    if name not in TEMPLATES:
        raise VaultError(f'unknown template {name}')
    tpl = dict(TEMPLATES[name])
    if name == 'retro':
        cols = entry.get('format') or RETRO_DEFAULT
        tpl['sections'] = [c for s in tpl['sections'] for c in (cols if s == '<columns>' else [s])]
    if name == 'custom':
        agenda = [a for a in (entry.get('format') or CUSTOM_DEFAULT) if a != 'Action items']
        tpl['sections'] = [c for s in tpl['sections'] for c in (agenda if s == '<agenda>' else [s])]
        tpl['owned'] = list(tpl['sections'])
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


def unmd(s):
    """Markdown export text reduced to plain text: links to their text, emphasis and escapes removed."""
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', str(s))
    s = re.sub(r'~~|\*\*|__', '', s)
    return re.sub(r'\\([\\`*_{}\[\]()#+\-.!|~>])', r'\1', s).strip()


def key_text(t):
    """A line's text for matching across copies: plain, markers and carried notes left out, lower case."""
    t = CHECKBOX.sub('', unmd(t))
    t = re.sub(r'^\s*(\u2705|\u2611|\u2714)\s*', '', t)
    t = CARRIED.sub('', DONE_WEEK.sub('', t))
    return re.sub(r'\s+', ' ', t).strip().lower()


def checked_of(path):
    """{occurrence date: {key texts of ticked items}} from an export that shows tick state (Google Docs: the
    markdown export, where a ticked item reads "- [x] text")."""
    if not path:
        return {}
    out, cur = {}, None
    p = Path(path)
    if not p.is_file():
        raise VaultError(f'{path} is a folder, not a file' if Path(path).is_dir() else f'no file {path}')
    for line in store.read_text(p, None).splitlines():
        h = re.match(r'^\s*#{1,6}\s+(.*)$', line)
        if h:
            od = occ_date(unmd(h[1]))
            if od:
                cur = od
            continue
        m = re.match(r'^\s*[-*+]\s+\[[xX]\]\s+(.*)$', line)
        if m and cur:
            out.setdefault(cur, set()).add(key_text(m[1]))
    return out


def is_done(text, od=None, checked=None):
    t = text.strip()
    return bool(DONE.match(t) or (checked and key_text(t) in checked.get(od, ())))


def norm_status(s):
    x = re.sub(r'[-_]', ' ', str(s or '')).strip().lower()
    return next((st for st in GOAL_STATUSES if x.startswith(st.lower())), str(s or '').strip())


def finished(status):
    return str(status or '').strip().lower() in FINISHED


def criterion(text, od, checked):
    t = text.strip()
    if t.startswith(CHANGED):
        return {'text': t[len(CHANGED):].strip(), 'done': False, 'changed': True, 'line': t}
    done = is_done(t, od, checked)
    plain = re.sub(r'^(\u2705|\u2611|\u2714|\[[xX ]\])\s*', '', t)
    if plain.startswith('~~') and plain.endswith('~~'):
        plain = plain[2:-2]
    return {'text': DONE_WEEK.sub('', plain).strip(), 'done': done, 'changed': False, 'line': t}


def parse_goals(items, od=None, checked=None):
    """Goals in a Goals section: blocks ("Goal G<n>: ...", "Set: · Target: · Status:", "Success criteria:",
    "Progress this week:"), legacy blocks with no ID, or 1.0 one-line goals ("G<n> <goal> (status: ...; target: ...)")."""
    goals = []
    rows = [(CARRIED.sub('', t).strip() if not GOAL_HEAD.match(unmd(t)) else unmd(t), b) for t, b in items if t.strip()]
    if not any(GOAL_HEAD.match(t) for t, _ in rows):
        for t, _ in rows:
            g = goal_fields(t)
            if g:
                goals.append({'id': g['id'], 'text': g['text'], 'set': '', 'target': g.get('target', ''),
                              'status': norm_status(g.get('status', '')), 'criteria': [], 'progress': [],
                              'placeholder': False, 'format': 'line'})
        return goals
    g, phase = None, 'progress'
    for t, bullet in rows:
        m = GOAL_HEAD.match(t)
        if m:
            text = m[2].strip()
            g = {'id': m[1].upper() if m[1] else None, 'text': text, 'set': '', 'target': '', 'status': '',
                 'criteria': [], 'progress': [], 'placeholder': not text or text == PLACEHOLDER or text.lower() == 'tbd',
                 'format': 'block'}
            goals.append(g)
            phase = 'progress'
            continue
        if not g:
            continue
        if LABEL_CRIT.match(t):
            phase = 'criteria'
            continue
        if LABEL_PROG.match(t):
            phase = 'progress'
            continue
        if not bullet or META.match(t):
            st = re.search(r'\bstatus\s*:\s*([^\u00b7|]+)', t, re.I)
            se = re.search(r'\bset\s*:\s*([^\u00b7|]+)', t, re.I)
            ta = re.search(r'\btarget\s*:\s*([^\u00b7|]+)', t, re.I)
            if st or se or ta:
                if st:
                    g['status'] = norm_status(st[1])
                if se:
                    g['set'] = se[1].strip()
                if ta:
                    g['target'] = ta[1].strip()
                continue
        if phase == 'criteria':
            g['criteria'].append(criterion(t, od, checked))
        else:
            g['progress'].append(t)
    return goals


def goal_history(doc, tpl, occs, checked=None):
    """[(occurrence, goals)] oldest first, each goal with an ID: one written in the record, or the ID of the same
    goal text earlier, or the next free number (legacy blocks with no ID)."""
    seq = sorted(occs, key=lambda s: occ_date(s['title']))
    parsed = [(o, parse_goals(items_of(sub(doc, o, 'Goals')), occ_date(o['title']), checked)) for o in seq]
    used = {g['id'] for _, gs in parsed for g in gs if g['id']}
    known = {}
    for _, gs in parsed:
        for g in gs:
            if g['placeholder'] and not g['id']:
                continue
            k = key_text(g['text'])
            if not g['id']:
                g['id'] = known.get(k) or next_goal_id(used)
                g['assigned'] = True
                used.add(g['id'])
            if not g['placeholder']:
                known[k] = g['id']
    return parsed


def next_goal_id(used):
    n = max((int(x[1:]) for x in used if re.fullmatch(r'G\d+', x or '')), default=0) + 1
    return f'G{n}'


def goal_block(g, set_default, done_week):
    """Outline lines for a goal carried to a new occurrence: open criteria as checkboxes, met ones as
    "✅ <criterion> (done week of <date>)", changed (↺) ones left behind; progress empty."""
    lines = [f'Goal {g["id"]}: {g["text"] or PLACEHOLDER}',
             f'Set: {g.get("set") or set_default} \u00b7 Target: {g.get("target") or "TBD"} \u00b7 Status: {g.get("status") or "Not started"}',
             'Success criteria:']
    for c in g.get('criteria') or []:
        if c['changed']:
            continue
        if not c['done']:
            lines.append(f'- [ ] {c["text"]}')
        elif c['line'].startswith(MET):
            lines.append(f'- {c["line"]}')
        else:
            lines.append(f'- {MET} {c["text"]} (done week of {done_week})')
    lines += ['', 'Progress this week:']  # the blank line keeps it out of the criteria list when rendered
    return lines


def criteria_sig(g):
    """The goal's criteria and whether each is met; changed (↺) lines stay in their occurrence, so they're left out."""
    return tuple(sorted((key_text(c['text']), c['done']) for c in g.get('criteria') or [] if not c['changed']))


def topic_names(root, fw, lib, entry):
    """First names for the topic headings: (the other person's, the user's), None where unknown."""
    library, _ = modules(fw)
    their = None
    pages = [p['page'] for p in entry.get('people') or []] or list(lib.get('people') or [])
    try:
        me = library.People(root, fw, library.settings(root, fw)).user_page()
    except (VaultError, AttributeError):
        me = None
    for pg in pages:
        if pg and pg != me:
            their = str(pg).split()[0]
            break
    return their, (str(me).split()[0] if me else None)


def display(title):
    """A template section's heading in a new occurrence: topic sections carry people's names (D185)."""
    their, mine = NAMES
    if title == 'Their topics' and their:
        return f"{their}'s topics"
    if title == 'My topics' and mine:
        return f"{mine}'s topics"
    return title


def sub(doc, occ, title):
    """The occurrence's sub-section with this template title; topic sections are found by the 1.0 heading
    ("Their topics", "My topics") or the named one ("<First name>'s topics")."""
    if not occ:
        return None
    kids = children(doc, occ)
    want = {title.lower(), display(title).lower()}
    hit = next((s for s in kids if s['title'].strip().lower() in want), None)
    if hit or title not in ('Their topics', 'My topics'):
        return hit
    mine = (NAMES[1] or '').lower()
    for s in kids:
        m = NAMED_TOPICS.match(s['title'].strip())
        if not m:
            continue
        is_mine = bool(mine) and m[1].strip().lower() == mine
        if (title == 'My topics') == is_mine:
            return s
    return None


def link_keys(text, cfg):
    """Work-item keys in text linked, only for the tracker projects in work-review.link-projects (D181); keys
    already inside a link are left alone."""
    wr = cfg.get('work-review') or {}
    projects = {p.upper() for p in wr.get('link-projects') or []}
    url = wr.get('key-url') or ''
    if not projects or '{key}' not in url:
        return text
    out, last = [], 0
    for m in re.finditer(r'\[[^\]\n]*\]\([^)\s]*\)|\b([A-Z][A-Z0-9]+)-(\d+)\b', text):
        if m[1] and m[1] in projects:
            out.append(text[last:m.start()] + f'[{m[0]}]({url.replace("{key}", m[0])})')
            last = m.end()
    return ''.join(out) + text[last:]


def unlink(s):
    return re.sub(r'\[([^\]\n]+)\]\([^()\s]+\)', r'\1', s)


def link_lines(lines, cfg):
    return [link_keys(x, cfg) if not x.lstrip().startswith('#') else x for x in lines]


def carried_items(doc, prev, tpl, history=None, checked=None, new_date=None):
    """{target section: [outline lines]} carried from occurrence prev: goal blocks (1:1s), open goal lines
    (projects), open items; finished items (ticked, struck through, ✅, [x]) stay behind."""
    out = {}
    if not prev:
        if 'goal-blocks' in [m for _, m in tpl['carry'].values()] and new_date:
            out['Goals'] = goal_block({'id': next_goal_id(set()), 'text': ''}, new_date, new_date)
        return out
    pd = occ_date(prev['title'])
    d = pd.isoformat()
    for src, (dst, mode) in tpl['carry'].items():
        if mode == 'goal-blocks':
            goals = next((gs for o, gs in history or [] if o is prev), None)
            if goals is None:
                goals = parse_goals(items_of(sub(doc, prev, src)), pd, checked)
            used = {g['id'] for _, gs in history or [] for g in gs if g['id']}
            open_ = [g for g in goals if not g['placeholder'] and not finished(g['status'])]
            lines = []
            for g in open_:
                lines += goal_block(g, d, d)
            if not open_:
                ph = next((g for g in goals if g['placeholder'] and g['id']), None)
                lines = goal_block({'id': ph['id'] if ph else next_goal_id(used), 'text': ''}, new_date or d, d)
            out[dst] = lines
            continue
        for text, bullet in items_of(sub(doc, prev, src)):
            if mode == 'goals':
                g = goal_fields(text)
                if g and finished(g.get('status')):
                    continue
                if not g and is_done(text, pd, checked):
                    continue
                # a project's goal or milestone stands until it's met: carried in the form it was written, unmarked
                out.setdefault(dst, []).append(('- ' if bullet else '') + text)
                continue
            if is_done(text, pd, checked) or NOTHING.match(CHECKBOX.sub('', unmd(text)).strip()):
                continue
            line = carry_line(CHECKBOX.sub('', text), d)
            # an open item keeps its checkbox (or gets one where the section uses them)
            box = CHECKBOX.match(text) or dst in tpl.get('checkbox', ())
            out.setdefault(dst, []).append(('- [ ] ' if box else '- ') + line)
    return out



# ---------- plan ----------

def runs_path(root, key):
    return cadence_dir(root, key) / 'runs.json'


def run_day(r):
    """The day a run's meeting was held: its held date, else the occurrence (a weekly one is its Monday)."""
    return day(r.get('held') or r['occurrence'])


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
    today = day(option(args, '--now')) if option(args, '--now') else date.today()
    base = day(option(args, '--date') or today.isoformat())
    if option(args, '--week-of'):
        base = day(option(args, '--week-of'))
        base -= timedelta(days=base.weekday())
        days = {base + timedelta(days=i) for i in range(7)}
    elif '--next-week' in args:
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
    # the calendar is the source of truth: a holiday or the user's own all-day time off makes the day a day off
    off = sorted({day(ev['start']).isoformat() for ev in events
                  if ev.get('start') and ev.get('kind') in ('holiday', 'out-of-office') and day(ev['start']) in days})
    known = set(str(x) for x in (sched_settings(root, fw).get('holidays') or []))
    ahead = sorted({day(ev['start']).isoformat() for ev in events
                    if ev.get('start') and ev.get('kind') in ('holiday', 'out-of-office')
                    and base <= day(ev['start']) <= base + timedelta(weeks=4)} - known)
    strangers = {}
    plain_idx = {k: idx.get(k) or [] for k in ('meetings', 'rejected', 'offered')}
    for ev in events:  # attendees without a page in series meetings, over the same four weeks as holidays
        if not ev.get('start') or ev.get('kind') in ('holiday', 'out-of-office') \
                or not base <= day(ev['start']) <= base + timedelta(weeks=4):
            continue
        if not library.match_one(ev, lcfg, plain_idx, people, ctxs, today).get('series'):
            continue  # a personal or unmatched event: its attendees aren't offered pages
        for a in ev.get('attendees') or []:
            a = a.get('email') if isinstance(a, dict) else a
            if a and not people.resolve(a) and not people.is_user(a):
                strangers.setdefault(str(a), []).append(ev.get('title'))
    for ev in events:
        if not ev.get('start') or day(ev['start']) not in days or ev.get('kind') in ('holiday', 'out-of-office'):
            continue
        if day(ev['start']).isoformat() in off:
            skipped.append({'title': ev.get('title'), 'start': ev.get('start'), 'reason': 'day off on the calendar'})
            continue
        m = library.match_one(ev, lcfg, {k: idx.get(k) or [] for k in ('meetings', 'rejected', 'offered')}, people, ctxs, today)
        key = m.get('series')
        group = subs.get(key)
        ckey = group[0] if group else key
        entry = (cfg.get('series') or {}).get(ckey)
        lib = library.series_map(lcfg).get(ckey) or {}
        if not key or entry is None or lib.get('type') not in TYPES or entry.get('status') == 'closed':
            sk = {'title': ev.get('title'), 'start': ev.get('start'), 'reason': m.get('reason') if not key else 'no prep for this series'}
            if not key and not m.get('ignored') and not m.get('rejected'):
                sk['ask'] = bool(m.get('ask'))  # false: offered before (library.py offered) and not due again
                if m.get('offered'):
                    sk['offered'] = m['offered']
            skipped.append(sk)
            continue
        if only and only not in (key, ckey):
            continue
        start = when(ev['start'])
        end = when(ev['end']) if ev.get('end') else start + timedelta(minutes=30)
        held = [r for r in idx.get('meetings') or [] if r.get('series') == key and r.get('status') in ('summarized', 'needs-summary')
                and str(r.get('start')) < str(ev['start'])]
        held.sort(key=lambda r: str(r['start']))
        floor = start.date() - timedelta(weeks=rhythm['lookback-weeks'])
        lib_held = day(held[-1]['start']) if held else None
        # a wrap recorded for an earlier occurrence counts as held too (a vault without recordings)
        wraps = [run_day(x) for x in (store.read_json(runs_path(root, ckey), default={}) or {}).get('runs') or []
                 if x.get('kind') == 'wrap' and run_day(x) < start.date()]
        cands = [x for x in (lib_held, max(wraps) if wraps else None) if x and x >= floor]
        last_held = max(cands) if cands else None
        frm = last_held or floor
        if entry.get('min-window-days'):
            frm = min(frm, start.date() - timedelta(days=entry['min-window-days']))
        runs = last_runs(root, ckey)
        wrapped = None if not last_held else bool(runs.get('wrap') and run_day(runs['wrap']) >= last_held)
        item = {'series': ckey, 'name': lib.get('name'), 'type': lib.get('type'), 'title': ev.get('title'),
                'start': start.isoformat(), 'end': end.isoformat(), 'event-id': ev.get('event-id'), 'confidence': m['confidence'],
                'occurrence': occurrence_name(entry.get('cadence', 'weekly'), start.date()),
                'window': {'from': frm.isoformat(), 'last-held': last_held.isoformat() if last_held else None},
                'last-wrapped': wrapped, 'triggers': {}}
        if (entry.get('record') or {}).get('their-doc'):
            item['their-doc'] = entry['record']['their-doc']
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
    return {'days': sorted(d.isoformat() for d in days), 'days-off': off, 'holidays-new': ahead,
            'attendees-without-page': [{'attendee': k, 'meetings': sorted(set(v))} for k, v in sorted(strangers.items())],
            'meetings': meetings, 'skipped': skipped,
            'morning-prep': rhythm['morning-prep'], 'end-of-day': rhythm['end-of-day']}


# ---------- occurrence ----------

def outline(name, sections, carried):
    lines = [f'# {name}', '']
    for s in sections:
        lines += [f'## {display(s)}', '']
        lines += carried.get(s, [])
        if carried.get(s):
            lines.append('')
    return lines


def all_occurrences(doc, tpl):
    if tpl['year']:
        return [s for y in year_sections(doc) for s in occurrences(doc, tpl, y)]
    return occurrences(doc, tpl)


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


def record_location(key, rec):
    """A local record's path: its location setting, else Work/Cadence/<series>/<series> Record.md (page names stay unique)."""
    return rec.get('location') or f'Work/Cadence/{key}/{key} Record.md'


def ensure_local_record(root, key, lib, rec, dump, dry=False):
    """A local record that doesn't exist yet is created from the Local record template (templates.md); returns its path."""
    if rec.get('platform', 'local') != 'local' or not dump or not str(dump).lower().endswith('.md'):
        return None
    p = Path(dump) if Path(dump).is_absolute() else Path(root) / dump
    if p.exists():
        return None
    want = Path(root) / record_location(key, rec)
    if p.resolve() != want.resolve():
        raise VaultError(f'{dump} doesn\'t exist and isn\'t this series\' record ({want.relative_to(root).as_posix()})')
    if dry:
        return p.relative_to(root).as_posix()
    p.parent.mkdir(parents=True, exist_ok=True)
    their = f'their-doc: "{rec["their-doc"]}"\n' if rec.get('their-doc') else ''
    today = now_date().isoformat()
    text = (f'---\ntype: meeting-record\ncreated: {today}\nupdated: {today}\ntags: [type/meeting-record, status/active]\n'
            f'aliases: []\nseries: {key}\nvisibility: {lib.get("visibility") or "private"}\n{their}---\n\n'
            + (f'Their document (a link only, never read or written here): [{lib.get("name") or key}]({rec["their-doc"]})\n\n'
               if rec.get('their-doc') else ''))
    with open(p, 'x', encoding='utf-8', newline='\n') as f:
        f.write(text)
    store.drop_placeholders(p)
    return p.relative_to(root).as_posix()


def project_page_rel(project):
    return f'Work/Cadence/{project}/{project} Project.md'


def ensure_project_page(root, key, lib, entry, dry=False):
    """A project series' context page, created from the Project page template (templates.md) when missing."""
    if lib.get('type') != 'project':
        return None
    project = entry.get('project') or key
    rel = project_page_rel(project)
    p = Path(root) / rel
    if p.exists() or dry:
        return None if p.exists() else rel
    p.parent.mkdir(parents=True, exist_ok=True)
    today = now_date().isoformat()
    text = (f'---\ntype: project-context\ncreated: {today}\nupdated: {today}\ntags: [type/project-context, status/active]\n'
            f'aliases: []\nproject: {project}\nvisibility: {lib.get("visibility") or "private"}\n'
            + ''.join(f'{k}:' + (f' {entry[k]}' if entry.get(k) else '') + '\n' for k in ('start', 'end', 'link'))
            + 'status: active\n---\n\n'
            f'# {entry.get("project-name") or project}\n\n## Goals and milestones\n\n## Decisions\n\n## Risks\n\n## Series\n\n'
            f'- [[{Path(record_location(key, entry.get("record") or {})).stem}|{lib.get("name") or key}]]\n\n'
            f'## Closing summary\n')
    with open(p, 'x', encoding='utf-8', newline='\n') as f:
        f.write(text)
    store.drop_placeholders(p)
    return rel


def cmd_occurrence(root, fw, key, d, dump, out, checked_file=None, dry=False):
    cfg, lib, entry = series_of(root, fw, key)
    tname, tpl = template_of(lib, entry)
    if not tpl:
        raise VaultError(f'series {key} keeps no record (standing groups stay in chat)')
    rec = entry.get('record') or {}
    if rec.get('platform') == 'none':
        raise VaultError(f'series {key} keeps no record (record platform none): there is no document to prepare')
    if rec.get('owner') == 'other':
        raise VaultError(f'series {key} uses the other person\'s document: write only through its section map')
    d = day(d)
    name = occurrence_name(entry.get('cadence', 'weekly'), d)
    if not dump and rec.get('platform', 'local') == 'local':
        dump = record_location(key, rec)  # a local record is found where it lives
    if not dump:
        raise VaultError(f'series {key} keeps its record on {rec.get("platform")}: read it and pass --dump')
    created = ensure_local_record(root, key, lib, rec, dump, dry)
    project_page = ensure_project_page(root, key, lib, entry, dry)
    early = {}
    if created:
        early['would-create-record' if dry else 'created-record'] = created
    if project_page:
        early['would-create-project-page' if dry else 'created-project-page'] = project_page
    doc = {'kind': 'local', 'sections': []} if dry and created else load_doc(root, fw, dump)
    checked = checked_of(checked_file)
    guide = next((s for s in doc['sections'] if s['title'].strip().lower() == 'agent guide'), None)
    sections = list(tpl['sections']) + (['Work review'] if work_review_on(lib, entry, cfg) else [])
    owned = [display(s) for s in tpl['owned'] if s in sections]
    if tpl['year']:
        y = str(d.year)
        years = year_sections(doc)
        ysec = next((s for s in years if s['title'].strip() == y), None)
        if not ysec:
            newer_first = [s for s in years if s['title'].strip() < y]
            yplace = ({'mode': 'before', 'path': newer_first[0]['path']} if newer_first else
                      {'mode': 'after', 'path': years[-1]['path']} if years else
                      {'mode': 'before', 'path': guide['path']} if guide else {'mode': 'end', 'path': None})
            focus = focus_carry(doc, years, y) if tname == '1on1' else []
            if not focus and tname == '1on1' and entry.get('focus'):
                focus = [f'## {FOCUS}', ''] + focus_lines(roles_line(root, fw, series_person(root, fw, lib, entry), doc['kind']), [], []) + ['']
            # a record of a 1:1 the other person leads keeps no Goal tracker: its goals are tracked in their document
            lines = [f'# {y}', ''] + (['## Goal tracker', ''] if tname == '1on1' else []) + focus
            if dry:  # show what the occurrence will look like once the year exists
                before = sorted((o for o in all_occurrences(doc, tpl) if occ_date(o['title']) < d), key=lambda o: occ_date(o['title']))
                pv = before[-1] if before else None
                hist = goal_history(doc, tpl, before, checked) if 'goal-blocks' in [m for _, m in tpl['carry'].values()] else None
                car = {k: link_lines(v, cfg) for k, v in carried_items(doc, pv, tpl, hist, checked, d.isoformat()).items()}
                early['occurrence-preview'] = outline(name, sections, car)
            return {'series': key, 'step': 'year', 'name': y, **early, 'dry-run': dry, 'outline': lines, 'outline-file': write_out(out, lines),
                    'place': yplace, 'allowed': [y], 'then': 'insert it, read the document again and run occurrence again'}
        occs = occurrences(doc, tpl, ysec)
        parent = ysec['path']
        tracker = sub(doc, ysec, 'Goal tracker')
        where = place(doc, occs, d, container_into=ysec, after=sub(doc, ysec, FOCUS) or tracker)
    else:
        occs = occurrences(doc, tpl)
        parent = ''
        where = place(doc, occs, d, end_before=guide)
    prev_all = all_occurrences(doc, tpl)
    path = (parent + ' > ' if parent else '') + name
    allowed = [parent] if parent else [name]
    write_paths = [f'{path} > {s}' for s in owned]
    if any(s['path'] == path for s in doc['sections']):
        return {'series': key, 'step': 'exists', 'name': name, 'path': path, 'allowed': write_paths}
    earlier = sorted((s for s in prev_all if occ_date(s['title']) < d), key=lambda s: occ_date(s['title']))
    prev = earlier[-1] if earlier else None
    history = goal_history(doc, tpl, earlier, checked) if 'goal-blocks' in [m for _, m in tpl['carry'].values()] else None
    carried = {k: link_lines(v, cfg) for k, v in carried_items(doc, prev, tpl, history, checked, d.isoformat()).items()}
    lines = outline(name, sections, carried)
    extra = dict(early)
    if tpl['year'] and tname == '1on1' and entry.get('focus') and not sub(doc, ysec, FOCUS):
        extra['focus-missing'] = 'this series keeps focus responsibilities: run cadence.py focus to insert the section'
    return {'series': key, 'step': 'occurrence', 'template': tname, 'name': name, 'path': path, 'dry-run': dry, **extra,
            'previous': prev['path'] if prev else None, 'carried': carried, 'outline': lines,
            'outline-file': write_out(out, lines), 'place': where, 'allowed': allowed, 'write-allowed': write_paths}



# ---------- carry (topic check) ----------

def find_occ(doc, d, tpl):
    """The occurrence for date d: the one dated d, else the weekly one ("Week of <Monday>") holding d, so the
    meeting's own date works as it does for occurrence and run record."""
    monday = d - timedelta(days=d.weekday())
    exact = weekly = None
    for s in doc['sections']:
        od = occ_date(s['title'])
        if od == d and exact is None:
            exact = s
        elif od == monday and s['title'].strip().lower().startswith('week of') and weekly is None:
            weekly = s
    return exact or weekly


def cmd_carry(root, fw, args):
    key = option(args, '--series')
    cfg, lib, entry = series_of(root, fw, key)
    _, tpl = template_of(lib, entry)
    d = day(option(args, '--date'))
    if not tpl or not tpl['topics']:
        return {'series': key, 'date': d.isoformat(), 'topics': [], 'note': 'this series keeps no topic sections; nothing to carry'}
    doc = load_doc(root, fw, option(args, '--dump'))
    checked = checked_of(option(args, '--checked'))
    occ = find_occ(doc, d, tpl)
    if not occ:
        raise VaultError(f'no occurrence for {d} in the document')
    d = occ_date(occ['title'])  # the occurrence's own date (a weekly one is its Monday)
    topics, n = [], 0
    for sec in tpl['topics']:
        for text, _ in items_of(sub(doc, occ, sec)):
            if is_done(text, d, checked):
                continue
            n += 1
            topics.append({'n': n, 'section': sec, 'heading': display(sec), 'text': text})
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
        if CARRIED.sub('', line).strip() not in {CARRIED.sub('', unlink(e)).strip() for e in existing}:
            new.append(link_keys(line, cfg))
    lines = [f'- {x}' for x in existing + new]
    out.update({'next': target_name, 'section': (mine['path'] if mine else f'{target["path"]} > {display("My topics")}') if target else None,
                'needs-occurrence': target is None, 'added': new, 'content': lines,
                'content-file': write_out(option(args, '--out'), lines)})
    return out


# ---------- goals ----------

def goal_link(doc, occ):
    t = occ_date(occ['title']).isoformat()
    if doc['kind'] == 'google-docs' and occ.get('heading-id'):
        return f'[{t}](#heading={occ["heading-id"]})'
    if doc['kind'] == 'local':
        return f'[{t}](#{occ["title"].strip().replace(" ", "%20")})'
    return t


def cmd_goals(root, fw, key, dump, year, out, checked_file=None):
    cfg, lib, entry = series_of(root, fw, key)
    tname, tpl = template_of(lib, entry)
    if not tpl or not tpl['year']:
        raise VaultError(f'series {key} has no goal tracker (1:1 records only)')
    if tname != '1on1':
        return {'series': key, 'goals': [], 'content': [], 'done': True,
                'note': 'a 1:1 the other person leads keeps no goal tracker in the user\'s record'}
    doc = load_doc(root, fw, dump)
    checked = checked_of(checked_file)
    years = year_sections(doc)
    if not years:
        raise VaultError('no year section in the document')
    ysec = next((s for s in years if s['title'].strip() == str(year)), None) if year else years[0]
    if not ysec:
        raise VaultError(f'no {year} section in the document')
    # IDs come from every occurrence so far; the tracker shows this year's
    history = goal_history(doc, tpl, all_occurrences(doc, tpl), checked)
    mine = {id(o) for o in occurrences(doc, tpl, ysec)}
    goals, seen, spoken = {}, {}, {}
    for n, (occ, gs) in enumerate(history):
        od = occ_date(occ['title']).isoformat()
        for g in gs:
            if g['placeholder']:
                continue
            before = seen.get(g['id'])
            discussed = (before is None or bool(g['progress']) or g['status'] != before['status']
                         or criteria_sig(g) != criteria_sig(before))
            seen[g['id']] = g
            if discussed:
                spoken[g['id']] = (od, n, occ)  # the last occurrence that changed it, in any year
            if id(occ) not in mine:
                continue
            # a goal only carried into this year's first occurrence keeps the date it was last discussed
            lo, ln, locc = spoken.get(g['id'], (od, n, occ))
            row = goals.setdefault(g['id'], {'id': g['id'], 'set': g['set'] or od, 'last': lo, 'last-n': ln,
                                             'occurrence': locc['path'], 'link': goal_link(doc, locc)})
            row.update(text=g['text'], target=g['target'] or row.get('target', ''), status=g['status'] or row.get('status', ''),
                       format=g['format'], **{'criteria-met': [c['text'] for c in g['criteria'] if c['done'] and not c['changed']],
                                              'criteria-open': [c['text'] for c in g['criteria'] if not c['done'] and not c['changed']]})
            if g.get('assigned'):
                row['id-assigned'] = True
            if discussed:
                row.update(last=od, **{'last-n': n, 'occurrence': occ['path'], 'link': goal_link(doc, occ)})
            if finished(row['status']):
                row.setdefault('closed', od)
            else:
                row.pop('closed', None)
    total = len(history)
    rows = sorted(goals.values(), key=lambda r: int(r['id'][1:]))
    for r in rows:
        f = []
        if not finished(r['status']):
            if r['status'] in ('At risk', 'Blocked'):
                f.append(r['status'].lower())
            if total - 1 - r['last-n'] >= STALE_OCCURRENCES:
                f.append('stale')
            if not r['criteria-open'] and not r['criteria-met']:
                f.append('no criteria')
        r['flags'] = f
        r.pop('last-n', None)
    lines = ['| Goal | Set | Target | Status | Last discussed | Closed |']
    for r in rows:
        lines.append(f'| {r["id"]} {cell(r["text"])} | {r["set"]} | {r["target"] or "TBD"} | {r["status"] or "Not started"} '
                     f'| {r["link"]} | {r.get("closed", "")} |')
    if not rows:
        lines = ['No goals yet.']
    return {'series': key, 'section': f'{ysec["path"]} > Goal tracker', 'goals': rows, 'content': lines,
            'content-file': write_out(out, lines)}


def cell(s):
    return str(s or '').replace('|', '/').replace('\n', ' ').strip()


def cmd_goal_apply(root, fw, args):
    """The occurrence's Goals section with approved goal-update proposals applied, for shared_doc.py next."""
    key = option(args, '--series')
    cfg, lib, entry = series_of(root, fw, key)
    _, tpl = template_of(lib, entry)
    if not tpl or 'goal-blocks' not in [m for _, m in tpl['carry'].values()]:
        raise VaultError(f'series {key} keeps no goal blocks (1:1 records only)')
    d = day(option(args, '--date'))
    doc = load_doc(root, fw, option(args, '--dump'))
    checked = checked_of(option(args, '--checked'))
    occ = find_occ(doc, d, tpl)
    if not occ:
        raise VaultError(f'no occurrence for {d} in the document')
    d = occ_date(occ['title'])  # the occurrence's own date (a weekly one is its Monday)
    sec = sub(doc, occ, 'Goals')
    if not sec:
        raise VaultError(f'occurrence {occ["path"]} has no Goals section')
    history = goal_history(doc, tpl, all_occurrences(doc, tpl), checked)
    goals = next(gs for o, gs in history if o is occ)
    used = {g['id'] for _, gs in history for g in gs if g['id']}
    ups = load_json_file(option(args, '--file'))
    ups = [ups] if isinstance(ups, dict) else ups
    stamp = d.isoformat()
    for u in ups:
        u = u.get('change', u) if isinstance(u, dict) else u
        if not isinstance(u, dict) or not u.get('goal'):
            raise VaultError('each update needs goal (an ID such as G2, or "new")')
        if str(u['goal']).lower() == 'new':
            if not str(u.get('text') or '').strip():
                raise VaultError('a new goal needs text')
            ph = next((g for g in goals if g['placeholder']), None)
            g = ph or {'id': next_goal_id(used), 'criteria': [], 'progress': [], 'set': '', 'target': '', 'status': ''}
            g.update(text=u['text'].strip(), placeholder=False, set=g.get('set') or stamp, format='block')
            used.add(g['id'])
            if not ph:
                goals.append(g)
        else:
            g = next((x for x in goals if x['id'] == str(u['goal']).upper()), None)
            if not g:
                raise VaultError(f'no goal {u["goal"]} in occurrence {occ["path"]}')
            if g['placeholder']:  # the placeholder block ("set a new goal together") takes its ID's first goal
                if not str(u.get('text') or '').strip():
                    raise VaultError(f'{g["id"]} is still the placeholder: give the goal\'s text to set it')
                g.update(text=u['text'].strip(), placeholder=False, set=g.get('set') or stamp, format='block')
        if u.get('status'):
            st = norm_status(u['status'])
            if st not in GOAL_STATUSES:
                raise VaultError(f'status must be one of {", ".join(GOAL_STATUSES)}')
            g['status'] = st
        if u.get('target'):
            g['target'] = day(u['target']).isoformat()
        open_ = {key_text(c['text']): c for c in g['criteria'] if not c['done'] and not c['changed']}
        for ch in u.get('criteria-change') or []:
            if not str(ch.get('why') or '').strip():
                raise VaultError(f'{g["id"]}: every criteria change needs its why')
            c = open_.get(key_text(ch.get('from') or ''))
            if not c:
                raise VaultError(f'{g["id"]}: no open criterion "{ch.get("from")}"; nothing is guessed')
            if not str(ch.get('to') or '').strip():
                raise VaultError(f'{g["id"]}: a criteria change needs the new wording (to)')
            i = g['criteria'].index(c)
            g['criteria'][i:i + 1] = [
                {'text': c['text'], 'done': False, 'changed': True, 'line': f'{CHANGED} {c["text"]} (changed {stamp}: {ch["why"].strip()})'},
                {'text': ch['to'].strip(), 'done': False, 'changed': False, 'line': ch['to'].strip()}]
            del open_[key_text(c['text'])]
        for t in u.get('criteria-done') or []:
            c = open_.get(key_text(t))
            if not c:
                raise VaultError(f'{g["id"]}: no open criterion "{t}" to mark met')
            c.update(done=True, line=f'{MET} {c["text"]}')
        for t in u.get('criteria') or []:
            if str(t).strip() and key_text(t) not in {key_text(c['text']) for c in g['criteria']}:
                g['criteria'].append({'text': str(t).strip(), 'done': False, 'changed': False, 'line': str(t).strip()})
        for t in u.get('progress') or []:
            if str(t).strip() and str(t).strip() not in g['progress']:
                g['progress'].append(str(t).strip())
    lead = []
    for t, b in items_of(sec):
        if GOAL_HEAD.match(unmd(t)):
            break
        lead.append(('- ' if b else '') + t)
    lines = lead[:]
    for g in goals:
        lines.append(f'Goal {g["id"]}: {g["text"] or PLACEHOLDER}')
        lines.append(f'Set: {g.get("set") or stamp} \u00b7 Target: {g.get("target") or "TBD"} \u00b7 Status: {g.get("status") or "Not started"}')
        lines.append('Success criteria:')
        for c in g['criteria']:
            if c['changed']:
                lines.append(f'- {c["line"]}')
            elif c['done']:
                lines.append(f'- {c["line"]}' if c['line'].startswith(MET) else f'- {MET} {c["text"]}')
            else:
                lines.append(f'- [ ] {c["text"]}')
        lines += ['', 'Progress this week:']  # as goal_block: kept out of the criteria list when rendered
        lines += [f'- {x}' for x in g['progress']]
    lines = link_lines(lines, cfg)
    return {'series': key, 'section': sec['path'], 'content': lines, 'content-file': write_out(option(args, '--out'), lines),
            'next': 'show the change, then write it with shared_doc.py next --section <section> --allowed <section>'}


# ---------- uncarry ----------

# ---------- focus responsibilities (D199, D201) ----------

FOCUS = 'Focus responsibilities'
FOCUS_HEAD = ['Responsibility', 'From', 'How often', 'Since']
FOCUS_ID = re.compile(r'^(F\d+)\s+(.*)$')
FOCUS_ACTIONS = ('add', 'change', 'drop')


def roles_mod(fw):
    modules(fw)
    import people as base  # noqa: E402
    import roles  # noqa: E402
    return base, roles


def series_person(root, fw, lib, entry):
    """The other person's page in a 1:1 series."""
    library, _ = modules(fw)
    try:
        me = library.People(root, fw, library.settings(root, fw)).user_page()
    except (VaultError, AttributeError):
        me = None
    pages = [p['page'] for p in entry.get('people') or []] or list(lib.get('people') or [])
    return next((pg for pg in pages if pg and pg != me), None)


def row_cells(text):
    t = text.strip()
    if not (t.startswith('|') and t.endswith('|')):
        return None
    return [c.strip() for c in t[1:-1].split('|')]


def parse_focus(sec):
    """(items, change lines) from a Focus responsibilities section."""
    items, changes, in_changes = [], [], False
    for text, bullet in items_of(sec):
        cells = row_cells(text)
        if cells is not None:
            if cells[0].lower() == FOCUS_HEAD[0].lower() or set(''.join(cells)) <= set('-: '):
                continue
            cells += [''] * (4 - len(cells))
            m = FOCUS_ID.match(cells[0])
            items.append({'id': m[1] if m else '', 'text': (m[2] if m else cells[0]).strip(), 'from': cells[1],
                          'often': cells[2], 'since': cells[3]})
            continue
        if text.lower().rstrip(':') == 'changes':
            in_changes = True
            continue
        if in_changes and bullet:
            changes.append(text)
    for it in items:
        if not it['id']:
            used = [int(i['id'][1:]) for i in items if i['id']]
            it['id'] = f'F{max(used, default=0) + 1}'
    return items, changes


def roles_line(root, fw, person, doc_kind):
    base, roles = roles_mod(fw)
    cfg, _ = roles.settings(root, fw)
    rec = base.people(root).get(person) if person else None
    ids = base.as_list((rec or {}).get('fm', {}).get('roles')) if rec else []
    names = []
    for r in cfg['roles']:
        if r['id'] in ids:
            if doc_kind == 'local':
                stem = Path(roles.page_rel(r)).stem
                names.append(f'[[{stem}]]' if stem == r['name'] else f'[[{stem}|{r["name"]}]]')
            else:
                names.append(f'[{r["name"]}]({r["shared-url"]})' if r.get('shared-url') else r['name'])
    return 'Roles: ' + (' \u00b7 '.join(names) if names else '(none set)')


def focus_lines(roles_l, items, changes):
    lines = [roles_l, '']
    if items:
        lines.append('| ' + ' | '.join(FOCUS_HEAD) + ' |')
        lines.append('|' + '---|' * len(FOCUS_HEAD))
        lines += [f'| {i["id"]} {cell(i["text"])} | {cell(i["from"])} | {cell(i["often"])} | {i["since"]} |' for i in items]
    else:
        lines.append('No focus responsibilities yet.')
    if changes:
        lines += ([''] if lines[-1] else []) + ['Changes:'] + [f'- {c}' for c in changes]
    return lines


def apply_focus(root, fw, items, changes, spec, d, occ_name):
    """items and change lines with the approved focus-update changes applied; refused changes listed, never guessed."""
    _, roles = roles_mod(fw)
    cfg, _ = roles.settings(root, fw)
    refused, pages = [], {}
    stamp = f'{d.isoformat()}' + (f' ({occ_name})' if occ_name else '')
    for ch in spec.get('changes') if isinstance(spec, dict) else spec or []:
        action, why = ch.get('action'), str(ch.get('why') or '').strip()
        if action not in FOCUS_ACTIONS:
            refused.append({'change': ch, 'reason': 'action must be add, change or drop'})
            continue
        if not why:
            refused.append({'change': ch, 'reason': 'every change needs its why'})
            continue
        src = None
        if ch.get('role'):
            try:
                role = roles.find_role(cfg, ch['role'])
            except VaultError as e:
                refused.append({'change': ch, 'reason': str(e)})
                continue
            if role['id'] not in pages:
                pages[role['id']] = roles.load_page(root, role)[1] or {'core': [], 'criteria': []}
            ref = next((i for i in pages[role['id']]['core'] + pages[role['id']]['criteria']
                        if i['id'] == str(ch.get('item') or '').upper()), None)
            if ch.get('item') and not ref:
                refused.append({'change': ch, 'reason': f'no item {ch.get("item")} on the {role["name"]} role page; never guessed'})
                continue
            src = (f'{role["name"]} {ref["id"]}' if ref else role['name'], ref)
        if action == 'add':
            text = str(ch.get('text') or (src[1]['text'] if src and src[1] else '')).strip()
            if not text:
                refused.append({'change': ch, 'reason': 'add needs text, or a role and item'})
                continue
            used = [int(i['id'][1:]) for i in items]
            it = {'id': f'F{max(used, default=0) + 1}', 'text': text, 'from': src[0] if src else 'Own',
                  'often': str(ch.get('often') or (dict(roles.GROUPS).get(src[1].get('group'), '') if src and src[1] else '')).strip(),
                  'since': d.isoformat()}
            items.append(it)
            changes.append(f'{stamp}: added {it["id"]} "{it["text"]}" \u00b7 why: {why}')
            continue
        it = next((i for i in items if i['id'] == str(ch.get('id') or '').upper()), None)
        if not it:
            refused.append({'change': ch, 'reason': f'no focus responsibility {ch.get("id")}; never guessed'})
            continue
        if action == 'drop':
            items.remove(it)
            changes.append(f'{stamp}: dropped {it["id"]} "{it["text"]}" \u00b7 why: {why}')
            continue
        before = dict(it)
        for k in ('text', 'often'):
            if str(ch.get(k) or '').strip():
                it[k] = str(ch[k]).strip()
        if src:
            it['from'] = src[0]
        what = '; '.join(f'{k} "{before[k]}" \u2192 "{it[k]}"' for k in ('text', 'from', 'often') if before[k] != it[k])
        if not what:
            refused.append({'change': ch, 'reason': 'nothing would change'})
            continue
        changes.append(f'{stamp}: changed {it["id"]} {what} \u00b7 why: {why}')
    return refused


def cmd_focus(root, fw, args):
    """A report's focus responsibilities on the year section of the 1:1 record the user leads, or on a contact page
    (the user's own, or for a 1:1 the other person leads); with --file, approved focus-update changes applied."""
    d = day(option(args, '--date')) if option(args, '--date') else now_date()
    occ_name = None
    if option(args, '--page'):
        base, _ = roles_mod(fw)
        person = base.link_name(option(args, '--page'))
        rec = base.need(base.people(root), person)
        doc = load_doc(root, fw, str(rec['path']))
        sec = next((s for s in doc['sections'] if s['title'].strip().lower() == FOCUS.lower()), None)
        top = [s for s in doc['sections'] if s['level'] == min((x['level'] for x in doc['sections']), default=1)]
        kids = children(doc, top[0]) if top else []
        place_ = ({'mode': 'after', 'path': kids[-1]['path']} if kids else
                  {'mode': 'into', 'path': top[0]['path']} if top else {'mode': 'end', 'path': None})
        allowed, key = [FOCUS], None
    else:
        key = option(args, '--series')
        cfg, lib, entry = series_of(root, fw, key)
        tname, tpl = template_of(lib, entry)
        if lib.get('type') != '1on1-user-leads' or not tpl or not tpl['year']:
            raise VaultError(f'series {key}: focus responsibilities go on the year section of a 1:1 the user leads; '
                             'for the user\'s own or a 1:1 the other person leads, use --page with the contact page')
        if (entry.get('record') or {}).get('owner') == 'other':
            raise VaultError(f'series {key} uses the other person\'s document, which is never written: use --page')
        person = series_person(root, fw, lib, entry)
        doc = load_doc(root, fw, option(args, '--dump'))
        years = year_sections(doc)
        y = option(args, '--year') or (years[0]['title'].strip() if years else None)
        ysec = next((s for s in years if s['title'].strip() == str(y)), None)
        if not ysec:
            raise VaultError(f'no {y or "year"} section in the document: run occurrence first')
        sec = sub(doc, ysec, FOCUS)
        tracker = sub(doc, ysec, 'Goal tracker')
        place_ = {'mode': 'after', 'path': tracker['path']} if tracker else {'mode': 'into', 'path': ysec['path']}
        allowed = [ysec['path']]
        occ = next((o for o in occurrences(doc, tpl, ysec) if occ_date(o['title']) == d), None)
        occ_name = occ['title'].strip() if occ else occurrence_name(entry.get('cadence', 'weekly'), d)
    items, changes = parse_focus(sec)
    refused = []
    if option(args, '--file'):
        refused = apply_focus(root, fw, items, changes, load_json_file(option(args, '--file')), d, occ_name)
    lines = focus_lines(roles_line(root, fw, person, doc['kind']), items, changes)
    out = {'series': key, 'person': person, 'items': items, 'changes': changes, 'refused': refused}
    if sec:
        out.update(step='write', section=sec['path'], allowed=[sec['path']] if not key else allowed + [sec['path']],
                   content=lines, **{'content-file': write_out(option(args, '--out'), lines)})
    else:
        outline_ = [f'# {FOCUS}', ''] + lines + ['']
        out.update(step='insert', outline=outline_, place=place_, allowed=allowed,
                   **{'outline-file': write_out(option(args, '--out'), outline_)})
    return out


def focus_carry(doc, years, new_year):
    """The previous year's focus responsibilities for the new year section, without its change lines."""
    older = [s for s in years if s['title'].strip() < new_year]
    if not older:
        return []
    sec = sub(doc, older[0], FOCUS)
    if not sec:
        return []
    items, _ = parse_focus(sec)
    if not items:
        return []
    roles_l = next((t for t, _ in items_of(sec) if t.startswith('Roles:')), 'Roles: (none set)')
    return [f'## {FOCUS}', ''] + focus_lines(roles_l, items, []) + ['']


def cmd_uncarry(root, fw, args):
    """Carried lines in occurrence D that were already ticked where they came from: the section text without
    them, for shared_doc.py next on the user's yes. Nothing else is removed."""
    key = option(args, '--series')
    cfg, lib, entry = series_of(root, fw, key)
    _, tpl = template_of(lib, entry)
    if not tpl:
        raise VaultError(f'series {key} keeps no record')
    d = day(option(args, '--date'))
    doc = load_doc(root, fw, option(args, '--dump'))
    checked = checked_of(option(args, '--checked'))
    occ = find_occ(doc, d, tpl)
    if not occ:
        raise VaultError(f'no occurrence for {d} in the document')
    d = occ_date(occ['title'])  # the occurrence's own date (a weekly one is its Monday)
    occ_by_date = {occ_date(s['title']): s for s in all_occurrences(doc, tpl)}
    sections = []
    for src, (dst, mode) in tpl['carry'].items():
        if mode != 'open':
            continue
        sec = sub(doc, occ, dst)
        if not sec:
            continue
        keep, drop = [], []
        for t, b in items_of(sec):
            m = CARRIED.search(t)
            origin = occ_by_date.get(day(m[1])) if m else None
            done_there = False
            if origin:
                k = key_text(t)
                done_there = any(key_text(x) == k and is_done(x, occ_date(origin['title']), checked)
                                 for x, _ in items_of(sub(doc, origin, src)))
            (drop if done_there else keep).append((t, b))
        if drop:
            lines = [('- ' + ('[ ] ' if dst in tpl.get('checkbox', ()) and not CHECKBOX.match(t) else '') + t) if b else t
                     for t, b in keep]
            sections.append({'section': sec['path'], 'remove': [t for t, _ in drop], 'content': lines})
    out = option(args, '--out')
    if out and sections:
        for i, s in enumerate(sections):
            s['content-file'] = write_out(out if len(sections) == 1 else f'{out}.{i + 1}', s['content'])
    return {'series': key, 'occurrence': occ['path'], 'sections': sections,
            'next': 'show what would be removed; on the user\'s yes write each with shared_doc.py next' if sections else 'nothing to remove'}


# ---------- message reminders ----------

def cmd_messages(root, fw, args):
    """Wrap message drafts in reminders mode: a base message per person plus at most messages.max-lines reminder
    lines, numbered across the wrap, required ones (asked for in the meeting) first, then the person's own new
    action items. With --send base or --send 1,3: the messages to send."""
    key = option(args, '--series')
    cfg, lib, entry = series_of(root, fw, key)
    msg = entry.get('messages') or {}
    cap = msg.get('max-lines', 4)
    drafts = load_json_file(option(args, '--file'))
    if not isinstance(drafts, list):
        raise VaultError('--file must hold a list of {person, base, lines: [{text, source}]}')
    excluded = set(msg.get('exclude') or [])
    n, out, refused = 0, [], []
    for dr in drafts:
        person = dr.get('person')
        if person in excluded:
            refused.append({'person': person, 'reason': 'excluded from message drafts'})
            continue
        if not str(dr.get('base') or '').strip():
            raise VaultError(f'{person}: a draft needs its base message')
        lines = []
        for ln in dr.get('lines') or []:
            src = ln.get('source')
            if src not in REMINDER_SOURCES:
                refused.append({'person': person, 'text': ln.get('text'),
                                'reason': 'reminders hold only what was asked for in the meeting or the person\'s own new '
                                          'action items; never the user\'s commitments, sensitive material or other sources'})
                continue
            if ln.get('sensitive'):
                refused.append({'person': person, 'text': ln.get('text'), 'reason': 'sensitive'})
                continue
            lines.append({'text': str(ln.get('text') or '').strip(), 'required': src == 'asked'})
        lines.sort(key=lambda x: not x['required'])
        kept, over = lines[:cap], lines[cap:]
        for x in kept:
            n += 1
            x['n'] = n
        out.append({'person': person, 'base': dr['base'].strip(), 'lines': kept, 'left-out': [x['text'] for x in over]})
    res = {'series': key, 'drafts': out, 'refused': refused, 'max-lines': cap,
           'next': 'show them; reply "send" for the base messages or "send 1, 3" to add those lines; nothing is sent before'}
    send = option(args, '--send')
    if send:
        pick = set() if send.strip().lower() in ('base', 'send') else {int(x) for x in re.findall(r'\d+', send)}
        known = {x['n'] for d in out for x in d['lines']}
        if pick - known:
            raise VaultError(f'no reminder line {sorted(pick - known)}')
        res['send'] = [{'person': d['person'], 'text': '\n'.join([d['base']] + [f'- {x["text"]}' for x in d['lines'] if x['n'] in pick])}
                       for d in out]
    return res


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
    _, _, entry = series_of(root, fw, key)
    rec = entry.get('record') or {}
    if rec.get('their-doc') and rec.get('owner') != 'other':
        return {'series': key, 'skipped': 'their document is kept as a link only; the user\'s notes are in the local record',
                'their-doc': rec['their-doc']}
    if not dump:
        raise VaultError('section-map needs --dump')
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
                'saved': now_date().isoformat()}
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


def resolve_priority(name, levels):
    """(code, on hold) for a tracker priority name: a configured name shows its code; a name with a leading code
    ("P1 Major") resolves to that code; anything else is shown as it is."""
    n = str(name or '').strip().lower()
    for code, names, hold in levels:
        if n in names:
            return code, hold
    m = re.match(r'^(p\d+)\b', n)
    if m:
        for code, names, hold in levels:
            if code.lower() == m[1] or m[1] in names:
                return code, hold
        return m[1].upper(), False
    return (str(name).strip() if name else '?'), False


def priority_rank(code, levels):
    """Sort rank of a shown priority code: its place in the configured levels (highest first), a P-code not
    configured by its number, anything else after every configured level."""
    for i, (c, _, _) in enumerate(levels):
        if c == code:
            return i
    m = re.match(r'^P(\d+)$', str(code))
    return int(m[1]) if m else len(levels)


def cmd_work_review(root, fw, key, items_file, since, out, scope=None):
    cfg, lib, entry = series_of(root, fw, key)
    items = load_json_file(items_file)
    if not isinstance(items, list):
        raise VaultError('--items must hold a JSON list of tracker items')
    levels = priority_levels(cfg)
    stale = cfg['work-review']['stale-days']
    since_d = day(since) if since else None
    groups = {'in-progress': [], 'todo': [], 'done': []}
    flags = {'blocked': 0, 'stale': 0, 'done-since': 0}
    for it in items:
        cat = it.get('status-category') or 'todo'
        if cat not in groups:
            raise VaultError(f'status-category must be todo, in-progress or done, not {cat}')
        code, hold = resolve_priority(it.get('priority'), levels)
        f = []
        status = str(it.get('status') or cat)
        if cat != 'done' and (it.get('blocked') or BLOCKED.search(status)):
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
        k = it.get('key', '')
        item = (f'[{k}]({it["url"]})' if it.get('url') and k else k) + f' ({code.lower()})'
        row = f'| {item} | {cell(it.get("title"))} | {cell(status)} | {days_in if isinstance(days_in, int) and cat != "done" else ""} | {", ".join(f)} |'
        groups[cat].append(((priority_rank(code, levels), -(days_in if isinstance(days_in, int) else -1)), row))
    tracker = cfg['work-review'].get('tracker') or 'the work tracker'
    head = (f'Refreshed from {tracker} {datetime.now().strftime("%Y-%m-%d %H:%M")} \u00b7 {scope or "open items and those done since last time"}'
            ' \u00b7 overwritten on each prep, so add discussion points under your topics.')
    rows = [r for cat in ('in-progress', 'todo', 'done') for _, r in sorted(groups[cat], key=lambda x: x[0])]
    lines = [head] + (['| Item | Summary | Status | Days in status | Flags |'] + rows if rows else ['Nothing open.'])
    return {'series': key, 'content': lines, 'flags': flags, 'content-file': write_out(out, lines)}

# ---------- briefings, runs ----------

def briefing_path(root, key, d):
    return Path(root) / 'Work' / 'Briefings' / day(d).isoformat() / f'{key} {day(d).isoformat()}.md'


def cmd_briefing(root, fw, action, key, d, file, changed=None):
    _, lib, entry = series_of(root, fw, key)
    p = briefing_path(root, key, d)
    if action == 'show':
        return {'series': key, 'path': p.relative_to(root).as_posix(), 'exists': p.is_file(),
                'text': store.read_text(p, None) if p.is_file() else None}
    body = store.read_text(Path(file or ''), None) if file and Path(file).is_file() else None
    if body is None:
        raise VaultError(f'{file} is a folder, not a file' if file and Path(file).is_dir()
                         else f'no file {file}' if file else 'briefing save needs --file <file>')
    if changed:
        notes = [x for x in store.read_text(Path(changed), None).splitlines() if x.strip()] if Path(changed).is_file() else None
        if notes is None:
            raise VaultError(f'{changed} is a folder, not a file' if Path(changed).is_dir() else f'no file {changed}')
        if notes:
            body = '## Changed since you last saw this\n\n' + '\n'.join(x if x.lstrip().startswith('-') else f'- {x}' for x in notes) \
                + '\n\n' + body
    refreshed = 0
    if p.is_file():
        m = re.search(r'^refreshed: (\d+)$', store.read_text(p, None), re.M)
        refreshed = int(m[1]) + 1 if m else 1
    created = now_date().isoformat()
    if p.is_file():
        m = re.search(r'^created: (\S+)$', store.read_text(p, None), re.M)
        created = m[1] if m else created
    head = ['---', 'type: briefing', f'created: {created}', f'updated: {now_date().isoformat()}', 'tags: [type/briefing, status/active]',
            'aliases: []', f'series: {key}', f'date: {day(d).isoformat()}', 'visibility: private', f'refreshed: {refreshed}', '---', '']
    body = re.sub(r'\A\s*# [^\n]*\n+', '', body)  # the script writes the one title
    head += [f'# Briefing: {lib.get("name") or key} {day(d).isoformat()}', '']
    their = (entry.get('record') or {}).get('their-doc')
    if their and their not in body:
        head += [f'Their document (a link only): [{lib.get("name") or key}]({their})', '']
    p.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(p, '\n'.join(head) + '\n' + body.rstrip('\n') + '\n')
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
    occ = day(str(option(args, '--occurrence') or '').replace('Week of ', '')).isoformat()
    rec = {'kind': kind, 'occurrence': occ, 'at': option(args, '--now') or stamp_now()}
    held = option(args, '--held')
    if held:
        rec['held'] = day(held).isoformat()  # the meeting's own date (a weekly occurrence is named by its Monday)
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
    today = now_date()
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
            'end-passed': bool(end and day(end) < now_date()),
            'page': project_page_rel(project),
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
    lines = store.page_head(Path(root) / 'Work' / 'Cadence' / 'Wrap Review.md', 'wrap-review', now_date().isoformat()) \
        + ['visibility: private', '---', '', '# Wrap Review', '',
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
            ind = lambda t: str(t or '').strip().replace('\r\n', '\n').replace('\n', '\n   ')  # noqa: E731  (more lines stay in the item)
            lines.append(f'{int(e["id"][1:])}. **{e["kind"]}**' + (f' ({", ".join(flags)})' if flags else '')
                         + f': {ind(ch.get("text", ""))}' + (f' → {ch["target"]}' if ch.get('target') else ''))
            lines.append(f'   - Why: {ind(e.get("why", "")).replace(chr(10) + "   ", chr(10) + "     ")}' + (f' ({e["visibility"]})' if e.get('visibility') else ''))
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
    store.write_text(p, '\n'.join(lines) + '\n')


def cmd_review(root, fw, action, args):
    cfg = settings(root, fw)
    if action == 'list':
        data = store.read_json(review_path(root), default={}) or {}
        rows = [e for e in data.get('entries') or [] if '--all' in args or e['status'] in ('pending', 'approved')]
        return {'entries': rows, 'pending': sum(1 for e in rows if e['status'] == 'pending'),
                'file': 'Work/Cadence/Wrap Review.md', 'auto-add-tracker-items': cfg['wrap']['auto-add-tracker-items']}
    result = {}
    stamp = now_date().isoformat()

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
                if n['kind'] == 'goal-update':
                    for k in ('criteria', 'criteria-done', 'progress'):
                        if k in ch and not (isinstance(ch[k], list) and all(isinstance(x, str) for x in ch[k])):
                            raise VaultError(f'goal-update {k} must be a list of texts')
                    for c in ch.get('criteria-change') or []:
                        if not isinstance(c, dict) or not str(c.get('from') or '').strip() or not str(c.get('to') or '').strip() \
                                or not str(c.get('why') or '').strip():
                            raise VaultError('each criteria-change needs from, to and why')
                if n['kind'] == 'focus-update':
                    for c in ch.get('changes') or [None]:
                        if not isinstance(c, dict) or c.get('action') not in FOCUS_ACTIONS or not str(c.get('why') or '').strip():
                            raise VaultError('focus-update needs change.changes: [{action add|change|drop, id or text or role and item, why}]')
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
            has_tpl = template_of(lib, e)[1] is not None
        except VaultError:
            has_tpl = True
        if has_tpl and rec.get('platform', 'local') == 'local' and rec.get('owner') != 'other' and lib.get('type') in TYPES \
                and lib.get('type') != 'standing-group' \
                and not (Path(root) / record_location(key, rec)).is_file():
            notes.append(f'{key}: no local record yet; the next prep creates it (cadence.py occurrence)')
        try:
            template_of(lib, e)
        except VaultError as ex:
            problems.append(f'{key}: {ex}')
    if not str(sched_settings(root, fw).get('timezone') or '').strip():
        zone = user_zone_name(root, fw)
        notes.append('the schedule has no timezone: scheduled triggers follow this computer\'s zone'
                     + (f' while meeting times follow {zone}; set it to {zone} (Operation: config schedule)' if zone
                        else '; set it to the user\'s timezone (Operation: config schedule)'))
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
    check_options(argv, __doc__)
    cmds = ('plan', 'occurrence', 'carry', 'goals', 'section-map', 'work-review', 'briefing', 'run', 'topics', 'project',
            'guide', 'check', 'review', 'goal-apply', 'uncarry', 'messages', 'links', 'focus')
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
        set_zone(root, fw)
        global TODAY
        TODAY = day(option(args, '--now')) if option(args, '--now') else None
        if cmd == 'plan':
            need(args, '--calendar')
            emit(cmd_plan(root, fw, args))
        if cmd == 'occurrence':
            need(args, '--series', '--date')
            emit(cmd_occurrence(root, fw, option(args, '--series'), option(args, '--date'), option(args, '--dump'), option(args, '--out'),
                                option(args, '--checked'), '--dry-run' in args))
        if cmd == 'carry':
            need(args, '--series', '--date', '--dump')
            emit(cmd_carry(root, fw, args))
        if cmd == 'goals':
            need(args, '--series', '--dump')
            emit(cmd_goals(root, fw, option(args, '--series'), option(args, '--dump'), option(args, '--year'), option(args, '--out'),
                           option(args, '--checked')))
        if cmd == 'goal-apply':
            need(args, '--series', '--date', '--dump', '--file')
            emit(cmd_goal_apply(root, fw, args))
        if cmd == 'focus':
            if not option(args, '--page'):
                need(args, '--series', '--dump')
            emit(cmd_focus(root, fw, args))
        if cmd == 'uncarry':
            need(args, '--series', '--date', '--dump')
            emit(cmd_uncarry(root, fw, args))
        if cmd == 'messages':
            need(args, '--series', '--file')
            emit(cmd_messages(root, fw, args))
        if cmd == 'links':
            need(args, '--series', '--file')
            cfg, _, _ = series_of(root, fw, option(args, '--series'))
            lines = link_lines(store.read_text(Path(option(args, '--file')), None).splitlines(), cfg)
            emit({'series': option(args, '--series'), 'content': lines, 'content-file': write_out(option(args, '--out'), lines)})
        if cmd == 'section-map':
            if not pos or pos[0] not in ('propose', 'save', 'check'):
                emit({'error': 'section-map needs propose, save or check'}, 2)
            need(args, '--series')
            r = cmd_section_map(root, fw, pos[0], option(args, '--series'), option(args, '--dump'), option(args, '--map'))
            emit(*r) if isinstance(r, tuple) else emit(r)
        if cmd == 'work-review':
            need(args, '--series', '--items')
            emit(cmd_work_review(root, fw, option(args, '--series'), option(args, '--items'), option(args, '--since'), option(args, '--out'),
                                 option(args, '--scope')))
        if cmd == 'briefing':
            if not pos or pos[0] not in ('save', 'show'):
                emit({'error': 'briefing needs save or show'}, 2)
            need(args, '--series', '--date')
            emit(cmd_briefing(root, fw, pos[0], option(args, '--series'), option(args, '--date'), option(args, '--file'),
                              option(args, '--changed')))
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
    except (VaultError, store.LockTimeout, OSError, ValueError) as e:
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
