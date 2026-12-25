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
A local page needs no loop: the script writes it and answers "done": true with "wrote".
A Google Docs call carries writeControl.requiredRevisionId and a Confluence call the next version number, so a
document changed since it was read refuses the write; read again and rerun. A local page is written by this
script itself, only if it still matches what was read (--expected <sha256> from sections, when given).

Section paths join headings with " > " (prefixed by the tab title when a Google document has several tabs);
a heading alone works when it is unique. A section's text runs to the next heading of any level. Content is
plain paragraphs, "- " bullets (indent two spaces per level), checkboxes ("- [ ] " or "- [x] "), links written
[text](url) ("#heading=<id>" links a heading in the same Google document) and markdown tables (first row the
header; in Google Docs a table follows the line before it); headings in content are refused. Comparisons ignore
checkbox markers and link targets. In a Google document, content that only adds lines at a section's end, or only
removes lines, is written as just that ("mode": "append" or "delete"), so ticked checkboxes stay ticked.
--allowed names the sections this meeting type may write (the section itself or a parent); others are refused.
Output is JSON on stdout. Exit codes: 0 done or a call to make, 1 error or refused.
"""
import hashlib, html, json, os, re, sys
sys.dont_write_bytecode = True  # no __pycache__ inside the vault's framework copy
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'core' / 'scripts'))
import store  # noqa: E402
from vault import VaultError, option, safe_path  # noqa: E402
from vault import check_options, error_text  # noqa: E402

SEP = ' > '
BULLET = re.compile(r'^(\s*)[-*]\s+(.*)$')
CHECK = re.compile(r'^\[([ xX])\]\s+')
LINK = re.compile(r'\[([^\]\n]+)\]\(([^()\s]+)\)')
ROW = re.compile(r'^\s*\|(.*)\|\s*$')
ROW_SEP = re.compile(r'^\s*\|?(\s*:?-{3,}:?\s*\|)*\s*:?-{3,}:?\s*\|?\s*$')
TABLE = 'table'


class Table(list):
    """Rows of cell texts; the first row is the header."""


def u16(s):
    """Length in UTF-16 code units, which Google Docs indexes count."""
    return len(s.encode('utf-16-le')) // 2


def cells_of(line):
    return [c.strip() for c in ROW.match(line)[1].split('|')]


def row_text(cells):
    return '| ' + ' | '.join(cells) + ' |'


def unlink(s):
    """Text with markdown links reduced to their text: [KEY-1](url) -> KEY-1."""
    return LINK.sub(lambda m: m[1], s)


def links_of(s):
    """(plain text, [(offset, length, url)]) with offsets in UTF-16 units."""
    out, plain, last = [], '', 0
    for m in LINK.finditer(s):
        plain += s[last:m.start()]
        out.append((u16(plain), u16(m[1]), m[2]))
        plain += m[1]
        last = m.end()
    return plain + s[last:], out


def link_style(u, tab):
    """A Docs link: a URL, or "#heading=<id>" for a heading in the same document."""
    if u.startswith('#heading='):
        hid = u.split('=', 1)[1]
        return {'heading': {'id': hid, 'tabId': tab}} if tab else {'headingId': hid}
    return {'url': u}


def norm_text(t):
    t = unlink(t).strip()
    if t.startswith('~~') and t.endswith('~~') and len(t) > 4:
        t = t[2:-2]
    if ROW.match(t):
        t = row_text(cells_of(t))
    return re.sub(r'\s+', ' ', CHECK.sub('', t)).strip()


def norm(items):
    """Comparable (text, bullet) pairs: blank lines and table separator rows dropped, links reduced to their text,
    checkbox markers left out (a Google document doesn't report them)."""
    return [(norm_text(t), b) for t, b in items if t.strip() and not ROW_SEP.match(t)]


# ---------- content ----------

def content_lines(path):
    """[(text, indent)] for paragraphs (indent None) and bullets, and [(Table, 'table')] for a markdown table."""
    text = Path(path).read_text(encoding='utf-8')
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if re.match(r'\s*#{1,6}\s', line):
            raise VaultError('content may not contain headings: they would create new sections')
        if ROW.match(line) or (ROW_SEP.match(line) and '|' in line):
            if ROW_SEP.match(line):
                continue
            if out and out[-1][1] == TABLE:
                out[-1][0].append(cells_of(line))
            else:
                out.append((Table([cells_of(line)]), TABLE))
            continue
        m = BULLET.match(line)
        if m:
            out.append((m[2].strip(), len(m[1].replace('\t', '  ')) // 2))
        else:
            out.append((line.strip(), None))
    for t, n in out:
        if n == TABLE and len({len(r) for r in t}) > 1:
            raise VaultError('every row of a table needs the same number of cells')
    return out


def as_pairs(lines):
    out = []
    for t, n in lines:
        if n == TABLE:
            out += [(row_text(r), False) for r in t]
        else:
            out.append((t, n is not None))
    return out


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
        if not p.exists():
            raise VaultError(f'no page {p}: create it first (a Meeting Cadence local record is created by cadence.py occurrence)')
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
                if e.get('table'):
                    rows = [[''.join((r.get('textRun') or {}).get('content', '') for x in c.get('content') or []
                                     for r in (x.get('paragraph') or {}).get('elements') or []).replace('\n', ' ').strip()
                             for c in row.get('tableCells') or []] for row in e['table'].get('tableRows') or []]
                    paras.append({'start': e.get('startIndex', 0), 'end': e['endIndex'], 'text': '', 'level': None,
                                  'bullet': False, 'rows': rows})
                continue
            runs = [r.get('textRun') or {} for r in para.get('elements') or []]
            text = ''.join(r.get('content', '') for r in runs).rstrip('\n')
            if text.strip() and all((r.get('textStyle') or {}).get('strikethrough') for r in runs if r.get('content', '').strip()):
                text = f'~~{text.strip()}~~'
            style = (para.get('paragraphStyle') or {}).get('namedStyleType', '')
            m = re.fullmatch(r'HEADING_([1-6])', style)
            paras.append({'start': e.get('startIndex', 0), 'end': e['endIndex'], 'text': text,
                          'level': int(m[1]) if m else None, 'bullet': 'bullet' in para,
                          'heading-id': (para.get('paragraphStyle') or {}).get('headingId')})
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
            items, spans = [], []
            for x in body:
                if 'rows' in x:
                    items += [(row_text(r), False) for r in x['rows']]
                    spans += [(x['start'], x['end'], True)] * len(x['rows'])
                else:
                    items.append((x['text'], x['bullet']))
                    spans.append((x['start'], x['end'], False))
            sections.append({'path': path, 'title': h['text'].strip(), 'level': h['level'], 'tab': tab_id,
                             'heading-id': h.get('heading-id'),
                             'head-start': h['start'], 'body-start': h['end'], 'body-end': body_end, 'seg-end': seg_end,
                             'items': items, 'spans': spans})
    if not d.get('revisionId'):
        raise VaultError('the Google Docs dump has no revisionId: read the document again with its revision')
    first = tabs[0]
    return {'kind': 'google-docs', 'id': d.get('documentId'), 'revision': d['revisionId'], 'sections': sections,
            'first-tab': first[0], 'first-seg-end': max((e.get('endIndex', 0) for e in first[2]), default=1)}


HEAD = re.compile(r'<h([1-6])[^>]*>(.*?)</h\1\s*>', re.S | re.I)


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def html_items(fragment):
    """(text, bullet) pairs: list items, paragraphs, task-list items as "[x] " or "[ ] " bullets, table rows as
    "| a | b |" lines."""
    items = []
    pat = (r'<table[^>]*>(?P<table>.*?)</table\s*>|<ac:task>(?P<task>.*?)</ac:task\s*>|<li[^>]*>(?P<li>.*?)</li\s*>'
           r'|<p[^>]*>(?P<p>.*?)</p\s*>')
    for m in re.finditer(pat, fragment, re.S | re.I):
        if m['table'] is not None:
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr\s*>', m['table'], re.S | re.I):
                items.append((row_text([strip_tags(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]\s*>', tr, re.S | re.I)]), False))
        elif m['task'] is not None:
            st = re.search(r'<ac:task-status>\s*(\w+)', m['task'])
            body = re.search(r'<ac:task-body>(.*?)</ac:task-body\s*>', m['task'], re.S)
            mark = '[x] ' if st and st[1].lower() == 'complete' else '[ ] '
            items.append((mark + strip_tags(body[1] if body else ''), True))
        elif m['li'] is not None:
            items.append((strip_tags(re.sub(r'<(ul|ol)[^>]*>.*', '', m['li'], flags=re.S | re.I)), True))
        else:
            items.append((strip_tags(m['p']), False))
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
    return store.read_text(p)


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

def entries_of(lines):
    """Content lines as builder entries: ('p', None, text), ('b', indent, text), ('t', None, Table)."""
    return [('t', None, t) if n == TABLE else ('p', None, t) if n is None else ('b', n, t) for t, n in lines]


def gdoc_build(tab, at, entries, prefix='', suffix='\n'):
    """Requests that insert entries (headings 'h', paragraphs 'p', bullets 'b', checkboxes as bullets whose text
    starts "[ ] ", tables 't') at index `at` as prefix + text + suffix, then style them. Links written
    [text](url) become linked text. Structural requests (bullets, tables) go last, highest position first, so each
    leaves the positions below it unchanged."""
    def rng(a, b):
        r = {'startIndex': a, 'endIndex': b}
        if tab:
            r['tabId'] = tab
        return r

    def loc(i):
        x = {'index': i}
        if tab:
            x['tabId'] = tab
        return x
    if entries and entries[0][0] == 't':
        entries = [('p', None, '')] + list(entries)
    paras, tables = [], []
    for k, n, x in entries:
        if k == 't':
            tables.append((len(paras) - 1, x))
            continue
        check = k == 'b' and CHECK.match(x)
        plain, links = links_of(CHECK.sub('', x) if check else x)
        lead = '\t' * n if k == 'b' else ''
        paras.append({'kind': k, 'n': n, 'text': lead + plain, 'links': [(o + len(lead), ln, u) for o, ln, u in links],
                      'preset': 'BULLET_CHECKBOX' if check else 'BULLET_DISC_CIRCLE_SQUARE'})
    joined = '\n'.join(p['text'] for p in paras)
    reqs = []
    if not paras and not prefix:
        return reqs
    reqs.append({'insertText': {'location': loc(at), 'text': prefix + joined + suffix}})
    pos = start = at + u16(prefix)
    for p in paras:
        p['a'], p['len'] = pos, u16(p['text'])
        pos += p['len'] + 1
    for p in paras:
        style = f'HEADING_{p["n"]}' if p['kind'] == 'h' else 'NORMAL_TEXT'
        reqs.append({'updateParagraphStyle': {'range': rng(p['a'], p['a'] + p['len'] + 1),
                                              'paragraphStyle': {'namedStyleType': style}, 'fields': 'namedStyleType'}})
    if paras:
        reqs.append({'deleteParagraphBullets': {'range': rng(start, pos)}})
    for p in paras:
        for o, ln, u in p['links']:
            reqs.append({'updateTextStyle': {'range': rng(p['a'] + o, p['a'] + o + ln), 'textStyle': {'link': link_style(u, tab)},
                                             'fields': 'link'}})
    structural, cur = [], None
    for p in paras + [None]:
        if p and p['kind'] == 'b' and cur and cur['preset'] == p['preset']:
            cur['b'] = p['a'] + p['len']
            continue
        if cur:
            structural.append((cur['a'], {'createParagraphBullets': {'range': rng(cur['a'], cur['b']),
                                                                    'bulletPreset': cur['preset']}}))
            cur = None
        if p and p['kind'] == 'b':
            cur = {'a': p['a'], 'b': p['a'] + p['len'], 'preset': p['preset']}
    for anchor, t in tables:
        i = paras[anchor]['a'] + paras[anchor]['len']
        structural.append((i, table_requests(t, i, rng, loc, tab)))
    for _, r in sorted(structural, key=lambda x: -x[0]):
        if isinstance(r, list):
            reqs += r
        else:
            reqs.append(r)
    return reqs


def table_requests(t, i, rng, loc, tab=None):
    """A table inserted at index i (the end of the paragraph before it), its cells filled last first; the header
    row bold, links in cells linked. Cell (r, c) starts at i + 4 + r * (2 * columns + 1) + 2 * c when empty."""
    rows, cols = len(t), len(t[0])
    reqs = [{'insertTable': {'rows': rows, 'columns': cols, 'location': loc(i)}}]
    base = lambda r, c: i + 4 + r * (2 * cols + 1) + 2 * c  # noqa: E731
    cells = [[links_of(x) for x in row] for row in t]
    for r in range(rows - 1, -1, -1):
        for c in range(cols - 1, -1, -1):
            if cells[r][c][0]:
                reqs.append({'insertText': {'location': loc(base(r, c)), 'text': cells[r][c][0]}})
    shift = 0
    for r in range(rows):
        for c in range(cols):
            s, links = cells[r][c]
            a = base(r, c) + shift
            if s:
                reqs.append({'updateTextStyle': {'range': rng(a, a + u16(s)), 'textStyle': {'bold': r == 0},
                                                 'fields': 'bold,link'}})
                for o, ln, u in links:
                    reqs.append({'updateTextStyle': {'range': rng(a + o, a + o + ln), 'textStyle': {'link': link_style(u, tab)},
                                                     'fields': 'link'}})
            shift += u16(s)
    return reqs


def gdoc_requests(tab, start, lines, delete=None, insert_at=None, prefix=''):
    """Requests that delete a range, then insert prefix + lines at insert_at and style them; the content's first
    paragraph starts at `start` once the insert is made."""
    reqs = []
    if delete and delete[1] > delete[0]:
        r = {'startIndex': delete[0], 'endIndex': delete[1]}
        if tab:
            r['tabId'] = tab
        reqs.append({'deleteContentRange': {'range': r}})
    suffix = '\n' if insert_at.get('trailing-newline') else ''
    return reqs + gdoc_build(tab, insert_at['index'], entries_of(lines), prefix=prefix, suffix=suffix)


def gdoc_replace(doc, s, lines):
    a, b, seg = s['body-start'], s['body-end'], s['seg-end']
    if b < seg:
        return gdoc_requests(s['tab'], a, lines, delete=(a, b), insert_at={'index': a, 'trailing-newline': True})
    if b > a:  # last section with text: the segment's final newline stays
        return gdoc_requests(s['tab'], a, lines, delete=(a, seg - 1), insert_at={'index': a})
    if not lines:
        return []
    return gdoc_requests(s['tab'], a, lines, insert_at={'index': a - 1}, prefix='\n')  # empty last section


def gdoc_append(doc, s, lines):
    """Requests that add lines at the end of section s, leaving what's there (and its ticked checkboxes) alone."""
    b, seg = s['body-end'], s['seg-end']
    if b < seg:
        return gdoc_requests(s['tab'], b, lines, insert_at={'index': b, 'trailing-newline': True})
    return gdoc_requests(s['tab'], seg, lines, insert_at={'index': seg - 1}, prefix='\n')


def gdoc_delete(doc, s, drop):
    """Requests that delete the paragraphs at the given item positions of section s, last first."""
    reqs = []
    for i in sorted(drop, reverse=True):
        a, b, _ = s['spans'][i]
        if b >= s['seg-end']:
            a, b = a - 1, b - 1
        r = {'startIndex': a, 'endIndex': b}
        if s['tab']:
            r['tabId'] = s['tab']
        reqs.append({'deleteContentRange': {'range': r}})
    return reqs


def gdoc_call(doc, reqs):
    return {'kind': 'google-docs-batch-update', 'documentId': doc['id'], 'requests': reqs,
            'writeControl': {'requiredRevisionId': doc['revision']}}


def inline_html(t):
    out, last = [], 0
    for m in LINK.finditer(t):
        out.append(html.escape(t[last:m.start()]))
        out.append(f'<a href="{html.escape(m[2], quote=True)}">{html.escape(m[1])}</a>')
        last = m.end()
    return ''.join(out) + html.escape(t[last:])


def html_of(lines):
    """Confluence storage format: paragraphs, bullet lists, task lists for "[ ] " bullets, tables, links."""
    out, open_ = [], None
    for t, n in lines + [('', 'end')]:
        kind = 'end' if n == 'end' else TABLE if n == TABLE else 'p' if n is None else 'task' if CHECK.match(t) else 'li'
        want = {'li': 'ul', 'task': 'ac:task-list'}.get(kind)
        if open_ and open_ != want:
            out.append(f'</{open_}>')
            open_ = None
        if want and not open_:
            out.append(f'<{want}>')
            open_ = want
        if kind == 'p':
            out.append(f'<p>{inline_html(t)}</p>')
        elif kind == 'li':
            out.append(f'<li>{inline_html(t)}</li>')
        elif kind == 'task':
            st = 'complete' if CHECK.match(t)[1].lower() == 'x' else 'incomplete'
            out.append(f'<ac:task><ac:task-status>{st}</ac:task-status><ac:task-body>{inline_html(CHECK.sub("", t))}'
                       '</ac:task-body></ac:task>')
        elif kind == TABLE:
            rows = ''.join('<tr>' + ''.join(f'<{"th" if i == 0 else "td"}>{inline_html(c)}</{"th" if i == 0 else "td"}>'
                                            for c in r) + '</tr>' for i, r in enumerate(t))
            out.append(f'<table><tbody>{rows}</tbody></table>')
    return ''.join(out)


def confluence_call(doc, body):
    return {'kind': 'confluence-page-update', 'pageId': doc['id'], 'title': doc['title'], 'version': doc['version'] + 1,
            'representation': 'storage', 'body': body}


def local_lines(lines):
    """Markdown lines for a local page; a table gets a blank line before and after it, so it renders, and so
    does a paragraph after a list, so it isn't read as part of the list's last item."""
    out, prev = [], None
    for t, n in lines:
        if n == TABLE:
            if out and out[-1].strip():
                out.append('')
            out += [row_text(t[0]), '|' + '|'.join(' --- ' for _ in t[0]) + '|'] + [row_text(r) for r in t[1:]]
            prev = 't'
        else:
            kind = 'p' if n is None else 'b'
            if prev == 't' or (prev == 'b' and kind == 'p'):
                out.append('')
            prev = kind
            out.append(('  ' * n + '- ' + t) if n is not None else t)
    return out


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
        store.replace_file(tmp, p)
    store.drop_placeholders(p)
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
        reqs = gdoc_build(doc['first-tab'], doc['first-seg-end'] - 1, [('h', 1, title)] + entries_of(lines),
                          prefix='\n', suffix='')
        return {'call': gdoc_call(doc, reqs)}
    if doc['kind'] == 'confluence':
        return {'call': confluence_call(doc, doc['body'] + f'<h1>{html.escape(title)}</h1>' + html_of(lines))}
    text = doc['text']
    nl = '\r\n' if '\r\n' in text else '\n'
    new = text.rstrip('\r\n') + nl + nl + f'## {title}' + nl + nl + nl.join(local_lines(lines)) + nl
    return {'wrote': str(doc['path']), 'sha256': local_write(doc, new, expected)}


# ---------- inserting a section tree ----------

class Outline(list):
    """outline_of's entries, with gaps: the positions of entries that follow a blank line in the outline."""
    gaps = frozenset()


def outline_of(path):
    """[(kind, level or indent, text)]: ('h', 1.., title) for headings (relative), ('p', None, text), ('b', n, text)."""
    out, gaps, blank = Outline(), set(), False
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if not line.strip():
            blank = True
            continue
        if blank and not (ROW_SEP.match(line) and '|' in line):
            gaps.add(len(out))
        blank = False
        m = re.match(r'(#{1,6})\s+(.*?)\s*$', line)
        b = BULLET.match(line)
        if ROW_SEP.match(line) and '|' in line:
            continue
        if ROW.match(line):
            if out and out[-1][0] == 't':
                out[-1][2].append(cells_of(line))
            else:
                out.append(('t', None, Table([cells_of(line)])))
        elif m:
            out.append(('h', len(m[1]), m[2]))
        elif b:
            out.append(('b', len(b[1].replace('\t', '  ')) // 2, b[2].strip()))
        else:
            out.append(('p', None, line.strip()))
    if not out or out[0][0] != 'h' or out[0][1] != 1:
        raise VaultError('the outline must start with a top heading (# Title)')
    if any(k == 'h' and n == 1 for k, n, _ in out[1:]):
        raise VaultError('the outline must have one top heading; put the rest under it (##, ###)')
    out.gaps = frozenset(gaps)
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
    return gdoc_build(tab, index, paras, prefix='\n' if lead else '', suffix='' if lead else '\n')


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
                group.append((x, TABLE if k == 't' else n))
        pos = at['head-start'] if at is not None else len(doc['body'])
        return {'done': False, 'section': new_path,
                'call': confluence_call(doc, doc['body'][:pos] + ''.join(frag) + doc['body'][pos:])}
    src = doc['text'].splitlines(keepends=True)
    nl = '\r\n' if '\r\n' in doc['text'] else '\n'
    rows = []
    for i, (k, n, x) in enumerate(paras):
        if k == 'h':
            rows += ['', '#' * n + ' ' + x, '']
            continue
        prev = paras[i - 1][0] if i else 'h'
        # blank lines follow the outline (a goal block's lines stay together, as the template writes them),
        # except that a table, or a paragraph after a list, always starts its own block, so tables render and
        # the paragraph isn't read as part of the list, and bullets in a row always stay one list
        gap = i in items.gaps and not (k == 'b' and prev == 'b')
        if prev != 'h' and (gap or k == 't' or prev == 't' or (k == 'p' and prev == 'b')) and rows and rows[-1]:
            rows.append('')
        rows += local_lines([(x, TABLE if k == 't' else n)])
        if k == 't':
            rows.append('')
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
    have, want = norm(s['items']), norm(as_pairs(lines))
    if have == want:
        return {'done': True, 'section': s['path']}
    if doc['kind'] == 'google-docs':
        # Leave existing paragraphs in place where only lines are added at the end or only lines are removed:
        # the API can't set a checkbox's ticked state, so rewriting would untick what people ticked.
        tail = tail_lines(lines, len(have)) if have and want[:len(have)] == have else None
        if tail:
            return {'call': gdoc_call(doc, gdoc_append(doc, s, tail)), 'done': False, 'section': s['path'], 'mode': 'append'}
        drop = removed(s['items'], want)
        if drop and not any(s['spans'][i][2] for i in drop):
            return {'call': gdoc_call(doc, gdoc_delete(doc, s, drop)), 'done': False, 'section': s['path'], 'mode': 'delete'}
    return dict(replace(doc, s, lines, expected), done=False, section=s['path'], mode='replace')


def tail_lines(lines, k):
    """The content lines after the first k comparable lines, or None when k falls inside a table."""
    seen = 0
    for i, (t, n) in enumerate(lines):
        if seen == k:
            return lines[i:]
        seen += len(norm(as_pairs([(t, n)])))
        if seen > k:
            return None
    return None


def removed(items, want):
    """Positions of the section's items to delete so what's left equals want, or None if more than deletions
    are needed."""
    keep, j = [], 0
    for i, (t, b) in enumerate(items):
        if not t.strip() or ROW_SEP.match(t):
            continue
        if j < len(want) and norm([(t, b)])[0] == want[j]:
            j += 1
        else:
            keep.append(i)
    return keep if j == len(want) and keep else None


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
    if isinstance(obj, dict) and obj.get('wrote'):
        obj['done'] = True  # a local page is written by this script itself: nothing is left to do or re-check
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))
    sys.exit(code)


def multi(args, name):
    return [args[i + 1] for i, a in enumerate(args) if a == name and i + 1 < len(args)]


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    check_options(argv, __doc__)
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
        print(f'error: {error_text(e)}', file=sys.stderr)
        emit({'error': error_text(e)}, 1)


if __name__ == '__main__':
    main(sys.argv[1:])
