"""Shared documents: read sections, and give the single next write call, with a revision check, for one section.

Usage (run in place, standard library only, Python 3.11+):
  python -E -P _2b/framework/modules/professional-base/scripts/shared_doc.py <command> <dump> [options]

sections <dump>                              the document's sections: path, level and text
next <dump> --section <path> --content <file> --allowed <path> [--allowed <path>]...
                                             the next call that makes the section's text equal the file's,
                                             or "done": true when it already does
guide <dump> --version <n> --content <file> [--title <heading>]
                                             whether the agent-guide section is missing, outdated or current,
                                             and the call that writes it (its text ends "guide-version: <n>")
insert <dump> --outline <file> (--into <path> | --before <path> | --after <path> | --end) --allowed <path>...
                                             the call that creates a new section tree (an occurrence with its
                                             sub-sections, a year): the outline is markdown whose top heading
                                             (#) becomes a child of --into (placed before its first child), a
                                             sibling before or after a section (after its sub-sections), or a
                                             top-level section at the end; "done": true when it already exists

The dump is what the agent read through its connector, saved to a temporary file: a Google Docs document
(JSON, with revisionId; tabs are read when present), a Confluence page (JSON with body.storage.value and
version.number), or a local markdown page (a .md path inside the vault, with --vault <root>).
The loop: read the document, run next, make the call exactly as given, read again, run next again, until done.
A Google Docs call carries writeControl.requiredRevisionId and a Confluence call the next version number, so a
document changed since it was read refuses the write; read again and rerun. A local page is written by this
script itself, only if it still matches what was read (--expected <sha256> from sections, when given).

Section paths join headings with " > " (prefixed by the tab title when a Google document has several tabs);
a heading alone works when it is unique. A section's text runs to the next heading of any level. Content is
plain paragraphs and "- " bullets (indent two spaces per level); headings in content are refused.
--allowed names the sections this meeting type may write (the section itself or a parent); others are refused.
Output is JSON on stdout. Exit codes: 0 done or a call to make, 1 error or refused.
"""
import hashlib, html, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'core' / 'scripts'))
import store  # noqa: E402
from vault import VaultError, option, safe_path  # noqa: E402

SEP = ' > '
BULLET = re.compile(r'^(\s*)[-*]\s+(.*)$')


def u16(s):
    """Length in UTF-16 code units, which Google Docs indexes count."""
    return len(s.encode('utf-16-le')) // 2


def norm(items):
    """Comparable (text, bullet) pairs, blank lines dropped."""
    return [(re.sub(r'\s+', ' ', t).strip(), b) for t, b in items if t.strip()]


# ---------- content ----------

def content_lines(path):
    text = Path(path).read_text(encoding='utf-8')
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if re.match(r'\s*#{1,6}\s', line):
            raise VaultError('content may not contain headings: they would create new sections')
        m = BULLET.match(line)
        if m:
            out.append((m[2].strip(), len(m[1].replace('\t', '  ')) // 2))
        else:
            out.append((line.strip(), None))
    return out


def as_pairs(lines):
    return [(t, n is not None) for t, n in lines]


def with_marker(lines, version):
    lines = [x for x in lines if not re.fullmatch(r'guide-version:\s*\d+', x[0])]
    return lines + [(f'guide-version: {version}', None)]


# ---------- loading ----------

def load(dump, root):
    p = Path(dump)
    if p.suffix.lower() == '.md':
        if not root:
            raise VaultError('a local page needs --vault <root>')
        p = safe_path(root, p if p.is_absolute() else Path(root) / p)
        return load_local(p)
    d = json.loads(p.read_text(encoding='utf-8'))
    if isinstance(d, dict) and ('documentId' in d or 'tabs' in d or 'revisionId' in d):
        return load_gdoc(d)
    storage = ((d.get('body') or {}).get('storage') or {}) if isinstance(d, dict) else {}
    if 'value' in storage:
        return load_confluence(d)
    raise VaultError('the dump is not a Google Docs document, a Confluence page or a .md page')


def gdoc_tabs(d):
    if d.get('tabs'):
        out = []

        def walk(tabs):
            for t in tabs:
                props = t.get('tabProperties') or {}
                body = ((t.get('documentTab') or {}).get('body') or {})
                out.append((props.get('tabId'), props.get('title') or '', body.get('content') or []))
                walk(t.get('childTabs') or [])
        walk(d['tabs'])
        return out
    return [(None, '', (d.get('body') or {}).get('content') or [])]


def load_gdoc(d):
    tabs = gdoc_tabs(d)
    sections = []
    for tab_id, tab_title, content in tabs:
        seg_end = max((e.get('endIndex', 0) for e in content), default=1)
        paras = []
        for e in content:
            para = e.get('paragraph')
            if para is None:
                continue
            text = ''.join((r.get('textRun') or {}).get('content', '') for r in para.get('elements') or []).rstrip('\n')
            style = (para.get('paragraphStyle') or {}).get('namedStyleType', '')
            m = re.fullmatch(r'HEADING_([1-6])', style)
            paras.append({'start': e.get('startIndex', 0), 'end': e['endIndex'], 'text': text,
                          'level': int(m[1]) if m else None, 'bullet': 'bullet' in para})
        stack = []
        heads = [i for i, x in enumerate(paras) if x['level']]
        for k, i in enumerate(heads):
            h = paras[i]
            stack = [s for s in stack if s[0] < h['level']] + [(h['level'], h['text'].strip())]
            nxt = heads[k + 1] if k + 1 < len(heads) else None
            body_end = paras[nxt]['start'] if nxt is not None else seg_end
            body = paras[i + 1:nxt]
            path = SEP.join(s[1] for s in stack)
            if len(tabs) > 1:
                path = tab_title + SEP + path
            sections.append({'path': path, 'title': h['text'].strip(), 'level': h['level'], 'tab': tab_id,
                             'head-start': h['start'], 'body-start': h['end'], 'body-end': body_end, 'seg-end': seg_end,
                             'items': [(x['text'], x['bullet']) for x in body]})
    if not d.get('revisionId'):
        raise VaultError('the Google Docs dump has no revisionId: read the document again with its revision')
    first = tabs[0]
    return {'kind': 'google-docs', 'id': d.get('documentId'), 'revision': d['revisionId'], 'sections': sections,
            'first-tab': first[0], 'first-seg-end': max((e.get('endIndex', 0) for e in first[2]), default=1)}


HEAD = re.compile(r'<h([1-6])[^>]*>(.*?)</h\1\s*>', re.S | re.I)


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def html_items(fragment):
    items = []
    for m in re.finditer(r'<li[^>]*>(.*?)</li\s*>|<p[^>]*>(.*?)</p\s*>', fragment, re.S | re.I):
        if m[1] is not None:
            items.append((strip_tags(re.sub(r'<(ul|ol)[^>]*>.*', '', m[1], flags=re.S | re.I)), True))
        else:
            items.append((strip_tags(m[2]), False))
    return items


def load_confluence(d):
    body = d['body']['storage']['value']
    heads = list(HEAD.finditer(body))
    sections, stack = [], []
    for k, h in enumerate(heads):
        level, title = int(h[1]), strip_tags(h[2])
        stack = [s for s in stack if s[0] < level] + [(level, title)]
        end = heads[k + 1].start() if k + 1 < len(heads) else len(body)
        sections.append({'path': SEP.join(s[1] for s in stack), 'title': title, 'level': level, 'head-start': h.start(),
                         'body-start': h.end(), 'body-end': end, 'items': html_items(body[h.end():end])})
    version = (d.get('version') or {}).get('number')
    if not isinstance(version, int):
        raise VaultError('the Confluence dump has no version.number: read the page again with its version')
    return {'kind': 'confluence', 'id': d.get('id'), 'title': d.get('title'), 'version': version,
            'body': body, 'sections': sections}


def read_raw(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def load_local(p):
    text = read_raw(p)
    lines = text.splitlines(keepends=True)
    heads, fence = [], False
    for i, line in enumerate(lines):
        if line.lstrip().startswith('```'):
            fence = not fence
        m = None if fence else re.match(r'(#{1,6})\s+(.*?)\s*#*\s*$', line.rstrip('\r\n'))
        if m:
            heads.append((i, len(m[1]), m[2]))
    sections, stack = [], []
    for k, (i, level, title) in enumerate(heads):
        stack = [s for s in stack if s[0] < level] + [(level, title)]
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        items = []
        for line in lines[i + 1:end]:
            m = BULLET.match(line.rstrip('\r\n'))
            items.append((m[2], True) if m else (line.strip(), False))
        sections.append({'path': SEP.join(s[1] for s in stack), 'title': title, 'level': level, 'head-start': i,
                         'body-start': i + 1, 'body-end': end, 'items': items})
    return {'kind': 'local', 'path': p, 'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
            'text': text, 'sections': sections}


def find(doc, path):
    exact = [s for s in doc['sections'] if s['path'] == path]
    if len(exact) == 1:
        return exact[0]
    tail = [s for s in doc['sections'] if s['path'].endswith(SEP + path) or s['title'] == path]
    if len(exact) > 1 or len(tail) > 1:
        raise VaultError(f'section "{path}" matches more than one heading; give the full path')
    if not tail:
        return None
    return tail[0]


# ---------- writing ----------

def gdoc_requests(tab, start, lines, delete=None, insert_at=None, prefix='', heading=None):
    """Requests that delete a range, insert prefix + lines at insert_at, and style the new paragraphs.

    The content's first paragraph starts at `start` once the insert is made."""
    def rng(a, b):
        r = {'startIndex': a, 'endIndex': b}
        if tab:
            r['tabId'] = tab
        return r
    reqs = []
    if delete and delete[1] > delete[0]:
        reqs.append({'deleteContentRange': {'range': rng(*delete)}})
    texts = ['\t' * (n or 0) + t if n is not None else t for t, n in lines]
    joined = '\n'.join(texts)
    trailing = insert_at is not None and insert_at.get('trailing-newline')
    if joined or prefix:
        loc = {'index': insert_at['index']}
        if tab:
            loc['tabId'] = tab
        reqs.append({'insertText': {'location': loc, 'text': prefix + joined + ('\n' if trailing else '')}})
    if heading:
        reqs.append({'updateParagraphStyle': {'range': rng(*heading), 'paragraphStyle': {'namedStyleType': 'HEADING_1'},
                                              'fields': 'namedStyleType'}})
    if not joined:
        return reqs
    end = start + u16(joined) + 1
    reqs.append({'updateParagraphStyle': {'range': rng(start, end), 'paragraphStyle': {'namedStyleType': 'NORMAL_TEXT'},
                                          'fields': 'namedStyleType'}})
    reqs.append({'deleteParagraphBullets': {'range': rng(start, end)}})
    runs, pos, cur = [], start, None
    for (t, n), txt in zip(lines, texts):
        a, b = pos, pos + u16(txt)
        if n is not None:
            cur = [cur[0], b] if cur else [a, b]
        elif cur:
            runs.append(cur)
            cur = None
        pos = b + 1
    if cur:
        runs.append(cur)
    for a, b in reversed(runs):  # last first: removing leading tabs shifts only later text
        reqs.append({'createParagraphBullets': {'range': rng(a, b), 'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'}})
    return reqs


def gdoc_replace(doc, s, lines):
    a, b, seg = s['body-start'], s['body-end'], s['seg-end']
    if b < seg:
        return gdoc_requests(s['tab'], a, lines, delete=(a, b), insert_at={'index': a, 'trailing-newline': True})
    if b > a:  # last section with text: the segment's final newline stays
        return gdoc_requests(s['tab'], a, lines, delete=(a, seg - 1), insert_at={'index': a})
    if not lines:
        return []
    return gdoc_requests(s['tab'], a, lines, insert_at={'index': a - 1}, prefix='\n')  # empty last section


def gdoc_call(doc, reqs):
    return {'kind': 'google-docs-batch-update', 'documentId': doc['id'], 'requests': reqs,
            'writeControl': {'requiredRevisionId': doc['revision']}}


def html_of(lines):
    out, in_list = [], False
    for t, n in lines:
        if n is not None and not in_list:
            out.append('<ul>')
            in_list = True
        if n is None and in_list:
            out.append('</ul>')
            in_list = False
        out.append(f'<li>{html.escape(t)}</li>' if n is not None else f'<p>{html.escape(t)}</p>')
    if in_list:
        out.append('</ul>')
    return ''.join(out)


def confluence_call(doc, body):
    return {'kind': 'confluence-page-update', 'pageId': doc['id'], 'title': doc['title'], 'version': doc['version'] + 1,
            'representation': 'storage', 'body': body}


def local_lines(lines):
    return [('  ' * n + '- ' + t) if n is not None else t for t, n in lines]


def local_write(doc, new_text, expected):
    p = doc['path']
    with store.lock(p.with_name(p.name + '.lock')):
        current = read_raw(p)
        sha = hashlib.sha256(current.encode('utf-8')).hexdigest()
        if sha != doc['sha256'] or (expected and sha != expected):
            raise VaultError(f'{p.name} changed since it was read: read it again and rerun')
        nl = '\r\n' if '\r\n' in current else '\n'
        new_text = new_text.replace('\r\n', '\n').replace('\n', nl)
        tmp = p.with_name(p.name + f'.{os.getpid()}.tmp')
        with open(tmp, 'w', encoding='utf-8', newline='') as f:
            f.write(new_text)
        os.replace(tmp, p)
    return hashlib.sha256(new_text.encode('utf-8')).hexdigest()


def replace(doc, s, lines, expected):
    """The call (or local write) that makes section s hold lines."""
    if doc['kind'] == 'google-docs':
        return {'call': gdoc_call(doc, gdoc_replace(doc, s, lines))}
    if doc['kind'] == 'confluence':
        body = doc['body'][:s['body-start']] + html_of(lines) + doc['body'][s['body-end']:]
        return {'call': confluence_call(doc, body)}
    src = doc['text'].splitlines(keepends=True)
    nl = '\r\n' if '\r\n' in doc['text'] else '\n'
    block = [nl] + [x + nl for x in local_lines(lines)] + ([nl] if s['body-end'] < len(src) else [])
    new = ''.join(src[:s['body-start']] + block + src[s['body-end']:])
    return {'wrote': str(doc['path']), 'sha256': local_write(doc, new, expected)}


def append_section(doc, title, lines, expected):
    if doc['kind'] == 'google-docs':
        idx = doc['first-seg-end'] - 1
        start = idx + 1 + u16(title) + 1
        reqs = gdoc_requests(doc['first-tab'], start, lines, insert_at={'index': idx}, prefix='\n' + title + '\n',
                             heading=(idx + 1, idx + 1 + u16(title) + 1))
        return {'call': gdoc_call(doc, reqs)}
    if doc['kind'] == 'confluence':
        return {'call': confluence_call(doc, doc['body'] + f'<h1>{html.escape(title)}</h1>' + html_of(lines))}
    text = doc['text']
    nl = '\r\n' if '\r\n' in text else '\n'
    new = text.rstrip('\r\n') + nl + nl + f'## {title}' + nl + nl + nl.join(local_lines(lines)) + nl
    return {'wrote': str(doc['path']), 'sha256': local_write(doc, new, expected)}


# ---------- inserting a section tree ----------

def outline_of(path):
    """[(kind, level or indent, text)]: ('h', 1.., title) for headings (relative), ('p', None, text), ('b', n, text)."""
    out = []
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        m = re.match(r'(#{1,6})\s+(.*?)\s*$', line)
        b = BULLET.match(line)
        if m:
            out.append(('h', len(m[1]), m[2]))
        elif b:
            out.append(('b', len(b[1].replace('\t', '  ')) // 2, b[2].strip()))
        else:
            out.append(('p', None, line.strip()))
    if not out or out[0][0] != 'h' or out[0][1] != 1:
        raise VaultError('the outline must start with a top heading (# Title)')
    if any(k == 'h' and n == 1 for k, n, _ in out[1:]):
        raise VaultError('the outline must have one top heading; put the rest under it (##, ###)')
    return out


def subtree_end(doc, s):
    """Where the section's sub-sections end: the next heading at its level or above, or None for the end."""
    secs = [x for x in doc['sections'] if x.get('tab') == s.get('tab')]
    i = secs.index(s)
    for x in secs[i + 1:]:
        if x['level'] <= s['level']:
            return x
    return None


def gdoc_insert(tab, index, paras, lead):
    """Insert paragraphs at index (the start of a paragraph), or, with lead, just before a segment's last newline."""
    def rng(a, b):
        r = {'startIndex': a, 'endIndex': b}
        if tab:
            r['tabId'] = tab
        return r
    texts = [('\t' * n + x) if k == 'b' else x for k, n, x in paras]
    loc = {'index': index}
    if tab:
        loc['tabId'] = tab
    joined = '\n'.join(texts)
    reqs = [{'insertText': {'location': loc, 'text': ('\n' + joined) if lead else (joined + '\n')}}]
    start = index + 1 if lead else index
    pos, spans = start, []
    for (k, n, x), txt in zip(paras, texts):
        spans.append((k, n, pos, pos + u16(txt) + 1, u16(txt)))
        pos += u16(txt) + 1
    for k, n, a, b, _ in spans:
        style = f'HEADING_{n}' if k == 'h' else 'NORMAL_TEXT'
        reqs.append({'updateParagraphStyle': {'range': rng(a, b), 'paragraphStyle': {'namedStyleType': style},
                                              'fields': 'namedStyleType'}})
    reqs.append({'deleteParagraphBullets': {'range': rng(start, pos)}})
    runs, cur = [], None
    for k, n, a, b, ln in spans:
        if k == 'b':
            cur = [cur[0], a + ln] if cur else [a, a + ln]
        elif cur:
            runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    for a, b in reversed(runs):
        reqs.append({'createParagraphBullets': {'range': rng(a, b), 'bulletPreset': 'BULLET_DISC_CIRCLE_SQUARE'}})
    return reqs


def cmd_insert(doc, outline, where, target, rules, expected):
    if not rules:
        raise VaultError('name the sections this meeting type may write with --allowed')
    items = outline_of(outline)
    title = items[0][2]
    anchor = None
    if where != 'end':
        anchor = find(doc, target)
        if not anchor:
            raise VaultError(f'no section "{target}" in the document')
    if where == 'into':
        base, parent = anchor['level'] + 1, anchor['path']
    elif where in ('before', 'after'):
        base = anchor['level']
        parent = SEP.join(anchor['path'].split(SEP)[:-1])
    else:
        base, parent = 1, ''
        if doc['kind'] == 'google-docs' and len({s.get('tab') for s in doc['sections']}) > 1:
            parent = next((s['path'].split(SEP)[0] for s in doc['sections'] if s.get('tab') == doc['first-tab']), '')
    new_path = (parent + SEP if parent else '') + title
    if any(s['path'] == new_path for s in doc['sections']):
        return {'done': True, 'exists': new_path}
    if not allowed(new_path, rules):
        raise VaultError(f'section "{new_path}" is not one this meeting type may create')
    paras = [(k, min(6, n + base - 1) if k == 'h' else n, x) for k, n, x in items]
    if any(k == 'h' and n + base - 1 > 6 for k, n, _ in items):
        raise VaultError('the outline would go deeper than six heading levels')
    if where == 'into':
        nxt = next((s for s in doc['sections'][doc['sections'].index(anchor) + 1:] if s.get('tab') == anchor.get('tab')), None)
        at = nxt if nxt and nxt['level'] > anchor['level'] else subtree_end(doc, anchor)
    elif where == 'before':
        at = anchor
    elif where == 'after':
        at = subtree_end(doc, anchor)
    else:
        at = None
    tab = anchor.get('tab') if anchor else doc.get('first-tab')
    if doc['kind'] == 'google-docs':
        if at is not None:
            reqs = gdoc_insert(tab, at['head-start'], paras, lead=False)
        else:
            seg = anchor['seg-end'] if anchor else doc['first-seg-end']
            reqs = gdoc_insert(tab, seg - 1, paras, lead=True)
        return {'done': False, 'section': new_path, 'call': gdoc_call(doc, reqs)}
    if doc['kind'] == 'confluence':
        frag, group = [], []
        for k, n, x in paras + [('h', 0, '')]:
            if k == 'h':
                if group:
                    frag.append(html_of(group))
                    group = []
                if n:
                    frag.append(f'<h{n}>{html.escape(x)}</h{n}>')
            else:
                group.append((x, n))
        pos = at['head-start'] if at is not None else len(doc['body'])
        return {'done': False, 'section': new_path,
                'call': confluence_call(doc, doc['body'][:pos] + ''.join(frag) + doc['body'][pos:])}
    src = doc['text'].splitlines(keepends=True)
    nl = '\r\n' if '\r\n' in doc['text'] else '\n'
    rows = []
    for k, n, x in paras:
        rows += ['', '#' * n + ' ' + x, ''] if k == 'h' else [local_lines([(x, n)])[0]]
    rows = [r for i, r in enumerate(rows) if r or (i and rows[i - 1])]
    block = nl.join(rows).strip('\r\n') + nl
    if at is not None:
        i = at['head-start']
        new = ''.join(src[:i]) + block + nl + ''.join(src[i:])
    else:
        new = doc['text'].rstrip('\r\n') + nl + nl + block
    return {'done': False, 'section': new_path, 'wrote': str(doc['path']), 'sha256': local_write(doc, new, expected)}


# ---------- commands ----------

def allowed(path, rules):
    """Whether a rule's headings appear, in order and together, in the section's path (the section or a parent)."""
    segs = path.split(SEP)
    for r in rules:
        rs = r.split(SEP)
        if any(segs[i:i + len(rs)] == rs for i in range(len(segs) - len(rs) + 1)):
            return True
    return False


def cmd_sections(doc):
    out = {'kind': doc['kind'], 'sections': [{'path': s['path'], 'level': s['level'],
                                              'text': [('- ' if b else '') + t for t, b in s['items'] if t.strip()]}
                                             for s in doc['sections']]}
    for k in ('revision', 'version', 'sha256'):
        if k in doc:
            out[k] = doc[k]
    return out


def cmd_next(doc, path, content, rules, expected):
    if not rules:
        raise VaultError('name the sections this meeting type may write with --allowed')
    s = find(doc, path)
    if not s:
        raise VaultError(f'no section "{path}" in the document')
    if not allowed(s['path'], rules):
        raise VaultError(f'section "{s["path"]}" is not one this meeting type may write')
    lines = content_lines(content)
    if norm(s['items']) == norm(as_pairs(lines)):
        return {'done': True, 'section': s['path']}
    return dict(replace(doc, s, lines, expected), done=False, section=s['path'])


def cmd_guide(doc, version, content, title, expected):
    lines = with_marker(content_lines(content), version)
    s = find(doc, title)
    if not s:
        return dict(append_section(doc, title, lines, expected), done=False, status='missing')
    found = [int(m[1]) for t, _ in s['items'] for m in [re.fullmatch(r'guide-version:\s*(\d+)', t.strip())] if m]
    if found and found[-1] >= version and norm(s['items']) == norm(as_pairs(lines)):
        return {'done': True, 'status': 'current', 'version': found[-1]}
    if found and found[-1] > version:
        return {'done': True, 'status': 'newer', 'version': found[-1], 'note': 'the document has a newer guide; left as it is'}
    return dict(replace(doc, s, lines, expected), done=False, status='outdated' if found else 'unversioned')


def emit(obj, code=0):
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def multi(args, name):
    return [args[i + 1] for i, a in enumerate(args) if a == name and i + 1 < len(args)]


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    if len(argv) < 2 or argv[0] not in ('sections', 'next', 'guide', 'insert'):
        sys.exit(__doc__)
    try:
        cmd, dump, args = argv[0], argv[1], argv[2:]
        root = option(args, '--vault')
        if root:
            root = Path(root).resolve()
            if not (root / '2b-instructions.md').is_file():
                raise VaultError(f'{root} is not a 2b vault (no 2b-instructions.md)')
        doc = load(dump, root)
        expected = option(args, '--expected')
        if cmd == 'sections':
            emit(cmd_sections(doc))
        if cmd == 'insert':
            if not option(args, '--outline'):
                raise VaultError('insert needs --outline <file>')
            where = [w for w in ('into', 'before', 'after') if option(args, f'--{w}')]
            if '--end' in args:
                where.append('end')
            if len(where) != 1:
                raise VaultError('insert needs exactly one of --into, --before, --after <path> or --end')
            emit(cmd_insert(doc, option(args, '--outline'), where[0], option(args, f'--{where[0]}'),
                            multi(args, '--allowed'), expected))
        content = option(args, '--content')
        if not content:
            raise VaultError(f'{cmd} needs --content <file>')
        if cmd == 'next':
            if not option(args, '--section'):
                raise VaultError('next needs --section <path>')
            emit(cmd_next(doc, option(args, '--section'), content, multi(args, '--allowed'), expected))
        v = option(args, '--version')
        if not (v and v.isdigit() and int(v) >= 1):
            raise VaultError('guide needs --version <whole number from 1>')
        emit(cmd_guide(doc, int(v), content, option(args, '--title') or 'Agent guide', expected))
    except (VaultError, ValueError, OSError, KeyError) as e:
        print(f'error: {e}', file=sys.stderr)
        emit({'error': str(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
