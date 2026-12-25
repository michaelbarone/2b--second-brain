"""Roles: role pages with core responsibilities, extra criteria for senior or lead holders, company references and
a change log; who holds each role; role changes since a date for 1:1 prep.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/professional-base/scripts/roles.py <command> --vault <root>

list                               every role: page, references, responsibilities by group, extra criteria levels,
                                   last change, active holders, problems
show <role>                        one role page read back: description, responsibilities, criteria, change log
examples                           the example roles to start from, with example core responsibilities
add <id> --name N [--example E] [--description D] [--visibility V] [--date D] [--dry-run]
                                   a new role: its settings entry and its page (from an example or blank)
change <role> --file <changes> [--date D] [--dry-run]
                                   responsibilities, criteria, references, name or description changed, each with
                                   its reason, logged with its effective date; returns the role-change topic lines
changes --since D [--role R | --person P]
                                   change-log entries made on or after D, with a "Role change" topic line for each
check                              roles without a page, pages without a role, pages with nothing in them,
                                   references that aren't registered sources, lines the page format doesn't read

<changes> is a JSON object: {"changes": [{"action": "add"|"change"|"drop", "id": "C3", "text": T, "group":
"daily"|"weekly"|"ongoing"|"per-event", "level": L (extra criteria), "done-when": T, "backup": T, "why": T,
"effective": D}], "references": {"add": [ids], "remove": [ids], "why": T}, "name": N, "description": D, "why": T}.
Role pages: Work/Roles/<role name>.md unless the role's page setting says otherwise.
Settings: _2b/config/professional-base.json (roles). See modules/professional-base/module.md.
Any command takes --now D: the date taken as today (tests, catching up).
Output is JSON on stdout. Exit codes: 0 done, 1 error or problems found, 2 usage.
"""
import json, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW_DEFAULT = HERE.parents[2]
sys.path.insert(0, str(FW_DEFAULT / 'core' / 'scripts'))
sys.path.insert(0, str(HERE))
import config  # noqa: E402
import people  # noqa: E402
import store  # noqa: E402
from vault import VaultError, framework_dir, option, root_from_args  # noqa: E402
from vault import check_options, error_text  # noqa: E402

NAME = 'professional-base'
FLAGS = {'--dry-run'}
GROUPS = [('daily', 'Daily'), ('weekly', 'Weekly'), ('ongoing', 'Ongoing'), ('per-event', 'Per event')]
GROUP_OF = {t.lower(): k for k, t in GROUPS}
CORE = 'Core responsibilities'
EXTRA = 'Extra criteria for senior and lead holders'
REFS = 'Company references'
LOG = 'Change log'
ITEM = re.compile(r'^-\s+(?:([CA]\d+)\s+)?(.*?)(?:\s+Done when:\s*(.*?))?(?:\s+Backup:\s*(.*?))?\s*$')
LOG_LINE = re.compile(r'^-\s+(\d{4}-\d\d-\d\d) \u00b7 effective (\d{4}-\d\d-\d\d) \u00b7 (.*?) \u00b7 why: (.*)$')
SEP = ' \u00b7 '

# Example roles to start from (modules/professional-base/roles-examples.md shows the same in a table).
EXAMPLES = {
    'support-tier-2': {
        'name': 'Support engineer, tier 2',
        'focus-areas': ['Ticket triage and resolution', 'customer communication', 'escalations', 'knowledge-base articles'],
        'checks': [{'id': 'waiting-on-engineer', 'description': 'Tickets waiting on the engineer past a set number of working hours'},
                   {'id': 'escalation-handoff', 'description': 'Escalations without a handoff note'}],
        'core': [('daily', 'Work the assigned ticket queue', 'every assigned ticket has a current status and a next step', ''),
                 ('daily', 'Answer customers within the agreed response times', 'no ticket waits on the engineer past the target', ''),
                 ('weekly', 'Write or update knowledge-base articles for repeated questions', 'repeated questions point to an article', ''),
                 ('per-event', 'Escalate with a complete handoff note', 'the next tier can act without asking again', '')]},
    'support-tier-3': {
        'name': 'Support engineer, tier 3',
        'focus-areas': ['Deep technical investigation', 'defect reports to engineering', 'coaching tier 2', 'recurring-problem analysis'],
        'checks': [{'id': 'stale-investigation', 'description': 'Investigations open past a set age without an update'},
                   {'id': 'defect-steps', 'description': 'Defects reported without reproduction steps'}],
        'core': [('daily', 'Move escalated investigations forward', 'each open investigation has an update and a next step', ''),
                 ('per-event', 'Report defects to engineering', 'each report has reproduction steps, impact and evidence', ''),
                 ('weekly', 'Coach tier 2 on what came up', 'tier 2 can handle the same problem next time', ''),
                 ('ongoing', 'Look for recurring problems', 'a recurring problem has an owner and a proposed fix', '')]},
    'sprint-engineer': {
        'name': 'Sprint engineer',
        'focus-areas': ['Planned work items', 'estimates', 'code review', 'delivery against the sprint'],
        'checks': [{'id': 'in-progress-age', 'description': 'Items in progress past a set number of working days'},
                   {'id': 'reviews-waiting', 'description': 'Reviews waiting on them'}],
        'core': [('daily', 'Keep their work items current', 'status and blockers are visible without asking', ''),
                 ('daily', 'Review teammates\' changes', 'no review waits on them past a working day', ''),
                 ('per-event', 'Estimate and commit at planning', 'commitments are ones they expect to keep', ''),
                 ('ongoing', 'Raise risks to the sprint early', 'a slip is known before the last day', '')]},
    'integration-engineer': {
        'name': 'Integration engineer',
        'focus-areas': ['Connecting systems and third-party services', 'interface contracts', 'partner coordination'],
        'checks': [{'id': 'partner-follow-up', 'description': 'Integration issues waiting on a partner without a follow-up date'}],
        'core': [('weekly', 'Follow up with partners on open issues', 'each open partner issue has a next date', ''),
                 ('per-event', 'Agree and record interface contracts before building', 'both sides work from the same written contract', ''),
                 ('ongoing', 'Keep integrations monitored', 'a failing integration is noticed before a customer reports it', '')]},
    'qa-engineer': {
        'name': 'QA engineer',
        'focus-areas': ['Test planning', 'automated and manual testing', 'defect quality', 'release readiness'],
        'checks': [{'id': 'testing-wait', 'description': 'Items waiting in testing past a set number of working hours'},
                   {'id': 'defect-quality', 'description': 'Defects without steps or severity'}],
        'core': [('daily', 'Test items as they reach testing', 'nothing waits in testing past the agreed time', ''),
                 ('per-event', 'Write a test plan for each release', 'the plan is reviewed before testing starts', ''),
                 ('per-event', 'Report defects with steps and severity', 'a developer can reproduce it from the report', ''),
                 ('weekly', 'Extend automated coverage', 'new behavior has automated tests', '')]},
    'implementation-engineer': {
        'name': 'Implementation engineer',
        'focus-areas': ['Customer onboarding and configuration', 'project milestones', 'handoff to support'],
        'checks': [{'id': 'milestone-date', 'description': 'Implementation milestones past their date'},
                   {'id': 'handoff-notes', 'description': 'Handoffs without notes'}],
        'core': [('weekly', 'Update each customer project\'s milestones', 'dates and risks are current for every project', ''),
                 ('per-event', 'Hand off to support with notes', 'support can take over without a meeting', ''),
                 ('ongoing', 'Keep the customer informed', 'the customer hears about a slip from them first', '')]},
}


TODAY = None  # --now D


def today():
    return TODAY or date.today().isoformat()


def day(s):
    try:
        return date.fromisoformat(str(s)).isoformat()
    except ValueError:
        raise VaultError(f'not a date (YYYY-MM-DD): {s}')


def settings(root, fw):
    cfg, errs = people.settings(root, fw)
    return cfg, errs


def references_of(role):
    refs = list(role.get('references') or [])
    if role.get('reference') and role['reference'] not in refs:
        refs.insert(0, role['reference'])
    return refs


def page_rel(role):
    p = str(role.get('page') or '').strip()
    if p:
        p = people.LINK.sub(lambda m: m[1], p)
        return p if p.endswith('.md') else p + '.md'
    return f'Work/Roles/{safe_name(role["name"])}.md'


def safe_name(s):
    return re.sub(r'[\\/:*?"<>|#^\[\]]', '-', str(s)).strip()


def holders(root, role_id):
    return sorted(n for n, r in people.people(root).items()
                  if role_id in people.as_list(r['fm'].get('roles')) and (r['fm'].get('person-status') or 'active') == 'active')


def find_role(cfg, rid):
    for r in cfg['roles']:
        if r['id'] == rid or r['name'].lower() == str(rid).lower():
            return r
    raise VaultError(f'no role {rid} in _2b/config/professional-base.json (roles.py list shows them)')


# ---------- the page ----------

def parse_page(text):
    """The page read back: frontmatter, title, description, responsibilities, criteria, log, and lines not read."""
    fm = people.frontmatter(text) or {}
    body = people.FM.sub('', text, count=1).replace('\r\n', '\n')
    page = {'fm': fm, 'title': '', 'description': [], 'core': [], 'criteria': [], 'log': [], 'unread': [], 'other': []}
    h2 = h3 = None
    for raw in body.split('\n'):
        line = raw.rstrip()
        if line.startswith('# ') and not page['title']:
            page['title'] = line[2:].strip()
            continue
        if line.startswith('## '):
            h2, h3 = line[3:].strip(), None
            if h2 not in (CORE, EXTRA, REFS, LOG):
                page['other'].append(line)
            continue
        if line.startswith('### '):
            h3 = line[4:].strip()
            if h2 not in (CORE, EXTRA, REFS, LOG):
                page['other'].append(line)
            continue
        if h2 is None:
            if line or page['description']:
                page['description'].append(line)
            continue
        if h2 == REFS or not line.strip() or (h2 in (CORE, EXTRA) and line.strip() == 'None yet.'):
            continue
        if h2 == LOG:
            m = LOG_LINE.match(line)
            if m:
                page['log'].append({'date': m[1], 'effective': m[2], 'what': m[3], 'why': m[4]})
            else:
                page['unread'].append({'section': LOG, 'line': line})
            continue
        if h2 in (CORE, EXTRA):
            m = ITEM.match(line) if line.startswith('- ') else None
            group = GROUP_OF.get((h3 or '').lower()) if h2 == CORE else None
            if not m or (h2 == CORE and not group) or (h2 == EXTRA and not h3):
                page['unread'].append({'section': h2 + (f' > {h3}' if h3 else ''), 'line': line})
                continue
            item = {'id': m[1] or '', 'text': m[2].strip(), 'done-when': (m[3] or '').strip(), 'backup': (m[4] or '').strip()}
            if h2 == CORE:
                item['group'] = group
                page['core'].append(item)
            else:
                item['level'] = h3
                page['criteria'].append(item)
            continue
        page['other'].append(line)
    while page['description'] and not page['description'][-1].strip():
        page['description'].pop()
    return page


def next_id(items, prefix):
    used = [int(i['id'][1:]) for i in items if i['id'].startswith(prefix) and i['id'][1:].isdigit()]
    return f'{prefix}{max(used, default=0) + 1}'


def assign_ids(page):
    assigned = []
    for items, prefix in ((page['core'], 'C'), (page['criteria'], 'A')):
        for it in items:
            if not it['id']:
                it['id'] = next_id(items, prefix)
                assigned.append(it['id'])
    return assigned


def item_line(it):
    s = f'- {it["id"]} {it["text"]}'
    if it.get('done-when'):
        s += f' Done when: {it["done-when"]}'
    if it.get('backup'):
        s += f' Backup: {it["backup"]}'
    return s


def render_page(role, page, refs, reg, updated):
    old = dict(page['fm'])
    # the kernel's order (type, created, updated, tags, aliases), then this module's fields, then any others
    fm = {'type': 'role', 'created': old.get('created') or updated, 'updated': updated,
          'tags': old.get('tags') or ['type/role', 'status/active'], 'aliases': old.get('aliases') or [],
          'role': role['id'], 'visibility': old.get('visibility') or 'org'}
    fm.update({k: v for k, v in old.items() if k not in fm})
    lines = ['---'] + [f'{k}: {people.dump_value(v)}' for k, v in fm.items()] + ['---', '', f'# {role["name"]}', '']
    if page['description']:
        lines += page['description'] + ['']
    lines += [f'## {REFS}', '']
    if refs:
        for r in refs:
            src = reg.get(r) or {}
            label = src.get('name') or r
            where = f'({src["locator"]})' if str(src.get('locator') or '').startswith('http') else ''
            lines.append(f'- `{r}`: {label} {where}'.rstrip() + ' (read live and cited; never copied here)')
    else:
        lines.append('None yet: link the company\'s position, ladder or expectations documents as registered sources.')
    lines += ['', f'## {CORE}', '']
    if not page['core']:
        lines += ['None yet.', '']
    for key, title in GROUPS:
        its = [i for i in page['core'] if i['group'] == key]
        if its:
            lines += [f'### {title}', ''] + [item_line(i) for i in its] + ['']
    levels = []
    for i in page['criteria']:
        if i['level'] not in levels:
            levels.append(i['level'])
    if levels:
        lines += [f'## {EXTRA}', '']
        for lv in levels:
            lines += [f'### {lv}', ''] + [item_line(i) for i in page['criteria'] if i['level'] == lv] + ['']
    if page['other']:
        lines += page['other'] + ['']
    lines += [f'## {LOG}', '']
    lines += [f'- {e["date"]}{SEP}effective {e["effective"]}{SEP}{e["what"]}{SEP}why: {e["why"]}' for e in page['log']] or ['None yet.']
    return '\n'.join(lines) + '\n'


def source_registry(root, fw):
    try:
        import sources
        return sources.by_id(sources.registry(root, fw))
    except (VaultError, OSError, ValueError, ImportError):
        return {}


def load_page(root, role):
    p = Path(root) / page_rel(role)
    if not p.exists():
        return p, None
    return p, parse_page(people.read_raw(p))


def summary(root, role, page, refs):
    counts = {k: sum(1 for i in page['core'] if i['group'] == k) for k, _ in GROUPS} if page else {}
    levels = sorted({i['level'] for i in page['criteria']}) if page else []
    return {'id': role['id'], 'name': role['name'], 'page': page_rel(role), 'exists': page is not None,
            'references': refs, 'responsibilities': counts, 'criteria-levels': levels,
            'last-change': page['log'][-1]['date'] if page and page['log'] else None,
            'shared-url': role.get('shared-url') or None, 'holders': holders(root, role['id'])}


# ---------- commands ----------

def cmd_list(root, fw):
    cfg, _ = settings(root, fw)
    out = []
    for r in cfg['roles']:
        _, page = load_page(root, r)
        out.append(summary(root, r, page, references_of(r)))
    return {'roles': out, 'problems': cmd_check(root, fw)['problems']}


def cmd_show(root, fw, rid):
    cfg, _ = settings(root, fw)
    role = find_role(cfg, rid)
    p, page = load_page(root, role)
    if page is None:
        raise VaultError(f'role {role["id"]} has no page at {page_rel(role)}: roles.py add, or set its page')
    out = summary(root, role, page, references_of(role))
    out.update({'description': '\n'.join(page['description']).strip(), 'core': page['core'], 'criteria': page['criteria'],
                'log': page['log'], 'unread': page['unread'], 'visibility': page['fm'].get('visibility')})
    return out


def cmd_examples():
    return {'examples': [{'id': k, 'name': v['name'], 'focus-areas': v['focus-areas'], 'checks': v['checks'],
                          'core': [{'group': g, 'text': t, 'done-when': d} for g, t, d, _ in v['core']]}
                         for k, v in EXAMPLES.items()],
            'note': 'none applies until the user picks it; change the wording to fit before adding'}


def write_roles(root, fw, roles, dry):
    return config.change(root, fw, NAME, 'roles', lambda over, parts, eff: config.set_at(over, parts, roles, eff), dry)


def cmd_add(root, fw, rid, args):
    cfg, _ = settings(root, fw)
    name = option(args, '--name')
    if not re.match(r'^[a-z0-9][a-z0-9-]*$', rid or ''):
        raise VaultError('a role ID is lower case letters, digits and hyphens, e.g. qa-engineer')
    if any(r['id'] == rid for r in cfg['roles']):
        raise VaultError(f'role {rid} already exists: change it with roles.py change')
    ex = EXAMPLES.get(option(args, '--example') or '') if option(args, '--example') else None
    if option(args, '--example') and not ex:
        raise VaultError(f'no example role {option(args, "--example")} (roles.py examples lists them)')
    name = name or (ex or {}).get('name')
    if not name:
        raise VaultError('add needs --name')
    d = day(option(args, '--date') or today())
    role = {'id': rid, 'name': name}
    desc = option(args, '--description') or ((', '.join(ex['focus-areas']).capitalize() + '.') if ex else '')
    if desc:
        role['description'] = desc
    if ex:
        role['focus-areas'] = list(ex['focus-areas'])
        role['checks'] = [dict(c, sharing='private') for c in ex['checks']]
    p = Path(root) / page_rel(role)
    if p.exists():
        raise VaultError(f'{page_rel(role)} already exists: set the role\'s page to it instead of adding a new one')
    page = {'fm': {'visibility': option(args, '--visibility') or 'org'}, 'title': name,
            'description': [desc] if desc else [], 'core': [], 'criteria': [], 'log': [], 'unread': [], 'other': []}
    for g, t, dw, bk in (ex or {}).get('core', []):
        page['core'].append({'id': next_id(page['core'], 'C'), 'group': g, 'text': t, 'done-when': dw, 'backup': bk})
    page['log'].append({'date': d, 'effective': d, 'what': 'role page created' + (f' from the example {option(args, "--example")}' if ex else ''),
                        'why': 'role set up'})
    text = render_page(role, page, [], source_registry(root, fw), d)
    dry = '--dry-run' in args
    res = write_roles(root, fw, cfg['roles'] + [role], dry)
    if not dry:
        p.parent.mkdir(parents=True, exist_ok=True)
        people.write_text(p, text)
    return {'role': role, 'page': page_rel(role), 'written': not dry, 'settings': res.get('file'),
            'content': text.split('\n') if dry else None}


def describe(action, it, before=None):
    if action == 'add':
        where = it['group'] if 'group' in it else it.get('level')
        return f'added {it["id"]} "{it["text"]}" ({where})'
    if action == 'drop':
        return f'dropped {it["id"]} "{it["text"]}"'
    parts = []
    if before['text'] != it['text']:
        parts.append(f'"{before["text"]}" \u2192 "{it["text"]}"')
    if before.get('group') != it.get('group') or before.get('level') != it.get('level'):
        parts.append(f'moved to {it.get("group") or it.get("level")}')
    if before.get('done-when') != it.get('done-when'):
        parts.append(f'done when "{it.get("done-when") or "(none)"}"')
    if before.get('backup') != it.get('backup'):
        parts.append(f'backup "{it.get("backup") or "(none)"}"')
    return f'changed {it["id"]} ' + ('; '.join(parts) or '(no difference)')


def topic_line(role_name, e):
    eff = f', effective {e["effective"]}' if e['effective'] != e['date'] else ''
    return f'Role change: {role_name}: {e["what"]} ({e["date"]}{eff})'


def cmd_change(root, fw, rid, args):
    cfg, _ = settings(root, fw)
    role = find_role(cfg, rid)
    p, page = load_page(root, role)
    if page is None:
        raise VaultError(f'role {role["id"]} has no page at {page_rel(role)}')
    if page['unread']:
        raise VaultError('the page has lines the role format doesn\'t read, so a write could lose them: '
                         + '; '.join(f'{u["section"]}: {u["line"]}' for u in page['unread'][:3]))
    spec = people_json(option(args, '--file'))
    d = day(option(args, '--date') or today())
    new_log, refused = [], []
    assigned = assign_ids(page)
    for a in assigned:
        new_log.append({'date': d, 'effective': d, 'what': f'ID {a} given to an item written without one', 'why': 'page tidied'})
    by_id = {i['id']: i for i in page['core'] + page['criteria']}
    for ch in spec.get('changes') or []:
        action = ch.get('action')
        why = str(ch.get('why') or '').strip()
        eff = day(ch.get('effective') or d)
        if not why:
            refused.append({'change': ch, 'reason': 'every change needs its reason (why)'})
            continue
        if action == 'add':
            text = str(ch.get('text') or '').strip()
            if not text:
                refused.append({'change': ch, 'reason': 'add needs text'})
                continue
            if ch.get('level'):
                it = {'id': next_id(page['criteria'], 'A'), 'level': str(ch['level']).strip(), 'text': text}
                target = page['criteria']
            elif ch.get('group') in GROUP_OF.values():
                it = {'id': next_id(page['core'], 'C'), 'group': ch['group'], 'text': text}
                target = page['core']
            else:
                refused.append({'change': ch, 'reason': 'add needs a group (daily, weekly, ongoing, per-event) or a level'})
                continue
            it.update({'done-when': str(ch.get('done-when') or '').strip(), 'backup': str(ch.get('backup') or '').strip()})
            target.append(it)
            by_id[it['id']] = it
            new_log.append({'date': d, 'effective': eff, 'what': describe('add', it), 'why': why})
        elif action in ('change', 'drop'):
            it = by_id.get(str(ch.get('id') or '').upper())
            if not it:
                refused.append({'change': ch, 'reason': f'no item {ch.get("id")} on the page; never guessed'})
                continue
            if action == 'drop':
                (page['core'] if it['id'].startswith('C') else page['criteria']).remove(it)
                del by_id[it['id']]
                new_log.append({'date': d, 'effective': eff, 'what': describe('drop', it), 'why': why})
                continue
            before = dict(it)
            for k in ('text', 'done-when', 'backup'):
                if k in ch:
                    it[k] = str(ch[k] or '').strip()
            if ch.get('group'):
                if not it['id'].startswith('C') or ch['group'] not in GROUP_OF.values():
                    refused.append({'change': ch, 'reason': 'group applies to core responsibilities: daily, weekly, ongoing or per-event'})
                    it.update(before)
                    continue
                it['group'] = ch['group']
            if ch.get('level'):
                if not it['id'].startswith('A'):
                    refused.append({'change': ch, 'reason': 'level applies to extra criteria'})
                    it.update(before)
                    continue
                it['level'] = str(ch['level']).strip()
            new_log.append({'date': d, 'effective': eff, 'what': describe('change', it, before), 'why': why})
        else:
            refused.append({'change': ch, 'reason': 'action must be add, change or drop'})
    refs = references_of(role)
    rch = spec.get('references') or {}
    reg = source_registry(root, fw)
    if rch.get('add') or rch.get('remove'):
        why = str(rch.get('why') or spec.get('why') or '').strip()
        if not why:
            refused.append({'change': rch, 'reason': 'reference changes need their reason (why)'})
        else:
            for r in rch.get('add') or []:
                if r not in refs:
                    if reg and r not in reg:
                        refused.append({'change': {'reference': r}, 'reason': 'not a registered source: register it first (core sources)'})
                        continue
                    refs.append(r)
                    new_log.append({'date': d, 'effective': d, 'what': f'added reference {r}', 'why': why})
            for r in rch.get('remove') or []:
                if r in refs:
                    refs.remove(r)
                    new_log.append({'date': d, 'effective': d, 'what': f'removed reference {r}', 'why': why})
    new_role = dict(role)
    for k in ('name', 'description'):
        if spec.get(k) and spec[k] != role.get(k):
            if not str(spec.get('why') or '').strip():
                refused.append({'change': {k: spec[k]}, 'reason': f'a {k} change needs its reason (why)'})
                continue
            new_log.append({'date': d, 'effective': d, 'what': f'{k} "{role.get(k) or ""}" \u2192 "{spec[k]}"', 'why': spec['why']})
            new_role[k] = spec[k]
            if k == 'description':
                page['description'] = [spec[k]]
    if new_role.get('name') != role['name'] and not role.get('page'):
        new_role['page'] = page_rel(role)  # the page keeps its file name; its title follows the new name
    new_role.pop('reference', None)
    new_role['references'] = refs
    if not refs:
        new_role.pop('references')
    if not new_log:
        return {'role': role['id'], 'written': False, 'refused': refused, 'log': [], 'topic-lines': []}
    page['log'] += new_log
    text = render_page(new_role, page, refs, reg, d)
    dry = '--dry-run' in args
    if new_role != role:
        write_roles(root, fw, [new_role if r['id'] == role['id'] else r for r in cfg['roles']], dry)
    if not dry:
        people.write_text(p, text)
    shown = [e for e in new_log if not e['what'].startswith('ID ')]
    return {'role': role['id'], 'page': page_rel(new_role), 'written': not dry, 'log': new_log, 'refused': refused,
            'holders': holders(root, role['id']),
            'topic-lines': [topic_line(new_role['name'], e) for e in shown],
            'content': text.split('\n') if dry else None}


def people_json(path):
    if not path:
        raise VaultError('--file <changes> is needed')
    if Path(path).is_dir():
        raise VaultError(f'{path} is a folder, not a file')
    try:
        data = json.loads(store.read_text(Path(path), None))
    except (OSError, ValueError) as e:
        raise VaultError(f'cannot read {path}: {e}')
    if not isinstance(data, dict):
        raise VaultError('--file must hold a JSON object with changes')
    return data


def cmd_changes(root, fw, args):
    cfg, _ = settings(root, fw)
    since = day(option(args, '--since') or '')
    if option(args, '--person'):
        ppl = people.people(root)
        rec = people.need(ppl, option(args, '--person'))
        ids = people.as_list(rec['fm'].get('roles'))
        roles = [r for r in cfg['roles'] if r['id'] in ids]
    elif option(args, '--role'):
        roles = [find_role(cfg, option(args, '--role'))]
    else:
        roles = cfg['roles']
    out = []
    for r in roles:
        _, page = load_page(root, r)
        for e in (page or {}).get('log') or []:
            if e['date'] >= since and not e['what'].startswith('ID ') and e['what'] != 'role page created' \
                    and not e['what'].startswith('role page created'):
                out.append(dict(e, role=r['id'], name=r['name'], **{'topic-line': topic_line(r['name'], e)}))
    return {'since': since, 'changes': out, 'topic-lines': [c['topic-line'] for c in out]}


def cmd_check(root, fw):
    cfg, errs = settings(root, fw)
    problems = []
    reg = source_registry(root, fw)
    pages = set()
    for r in cfg['roles']:
        rel = page_rel(r)
        pages.add(rel)
        p, page = load_page(root, r)
        if not rel.startswith('Work/Roles/'):
            problems.append({'kind': 'role-page-elsewhere', 'role': r['id'], 'page': rel,
                             'detail': 'role pages live in Work/Roles/; offer roles.py add for a new page that links this one'})
        if page is None:
            problems.append({'kind': 'role-page-missing', 'role': r['id'], 'page': rel})
            continue
        refs = references_of(r)
        if not refs and not page['core']:
            problems.append({'kind': 'role-page-empty', 'role': r['id'], 'detail': 'no references and no core responsibilities'})
        for x in refs:
            if reg and x not in reg:
                problems.append({'kind': 'role-reference-unregistered', 'role': r['id'], 'reference': x})
        if page['unread']:
            problems.append({'kind': 'role-page-unread', 'role': r['id'], 'lines': page['unread'][:5]})
        if any(not i['id'] for i in page['core'] + page['criteria']):
            problems.append({'kind': 'role-item-without-id', 'role': r['id'], 'detail': 'the next roles.py change gives it one'})
    for p in sorted((Path(root) / 'Work' / 'Roles').glob('*.md')) if (Path(root) / 'Work' / 'Roles').exists() else []:
        rel = p.relative_to(root).as_posix()
        if rel not in pages:
            problems.append({'kind': 'role-page-without-role', 'page': rel})
    return {'ok': not problems, 'roles': len(cfg['roles']), 'problems': problems}


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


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


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
    if option(argv, '--now'):
        global TODAY
        TODAY = day(option(argv, '--now')[:10])
    cmds = ('list', 'show', 'examples', 'add', 'change', 'changes', 'check')
    if not argv or argv[0] not in cmds:
        print(__doc__)
        sys.exit(2)
    try:
        args = argv[1:]
        cmd = argv[0]
        if cmd == 'examples':
            emit(cmd_examples())
        root = root_from_args(args)
        fw = framework_dir(root, option(args, '--framework') or FW_DEFAULT)
        pos = positional_args(args)
        if cmd == 'list':
            emit(cmd_list(root, fw))
        if cmd == 'check':
            out = cmd_check(root, fw)
            emit(out, 0 if out['ok'] else 1)
        if cmd == 'changes':
            emit(cmd_changes(root, fw, args))
        if len(pos) != 1:
            raise VaultError(f'{cmd} needs one role')
        if cmd == 'show':
            emit(cmd_show(root, fw, pos[0]))
        if cmd == 'add':
            emit(cmd_add(root, fw, pos[0], args))
        emit(cmd_change(root, fw, pos[0], args))
    except (VaultError, ValueError, OSError) as e:
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
