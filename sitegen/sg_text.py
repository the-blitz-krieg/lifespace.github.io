"""Text helpers: escaping, typographic quotes, inline Markdown, block Markdown, placeholders."""
import html
import re

import markdown as _md

LINK = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
TOKEN = re.compile(r'\{\{([A-Z_]+)((?:\s+[a-z]+(?:="[^"]*"|=\d+)?)*)\s*\}\}')
OWNER = re.compile(r'\{\{(OWNER|AUTHOR|REVIEWER):\s*([^}]*)\}\}')
INLINE_KEYS = ('PHONE_CA', 'HQ_ADDRESS_HALIFAX', 'HOURS_CA', 'TRADE_EMAIL', 'WHATSAPP_IN', 'PHONE_IN',
               'OFFICE_ADDRESS_IN', 'HOURS_IN', 'TRADE_EMAIL_IN')
KEY_LABEL = {'PHONE_CA': 'Canada phone number', 'HQ_ADDRESS_HALIFAX': 'Halifax headquarters address', 'HOURS_CA': 'Canada office hours',
             'TRADE_EMAIL': 'trade email address', 'WHATSAPP_IN': 'India WhatsApp number', 'PHONE_IN': 'India phone number',
             'OFFICE_ADDRESS_IN': 'India office address', 'HOURS_IN': 'India office hours', 'TRADE_EMAIL_IN': 'India trade email address'}


def esc(s):
    return html.escape(str(s), quote=True)


def smart(s):
    s = re.sub(r"(?<=[A-Za-z0-9])'(?=[A-Za-z])", '’', s)
    s = re.sub(r"(?<=[A-Za-z0-9.,!?])'", '’', s)
    s = re.sub(r"'(?=[A-Za-z0-9])", '‘', s)
    s = re.sub(r'(?<![=\w])"(?=[A-Za-z0-9])', '“', s)
    s = re.sub(r'(?<=[A-Za-z0-9.,!?%)])"', '”', s)
    return s


def slug(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'[‘’\']', '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]


def safe_url(u):
    if re.fullmatch(r'/[a-z0-9\-/._]*', u) or u.startswith('#') or re.match(r'https://[a-z0-9.\-]+(/|$)', u) or u.startswith('mailto:') or u.startswith('tel:'):
        return u
    raise ValueError('unsafe url: ' + u)


class Marks:
    """Collects placeholders a page still needs from the owner. Preview and staging builds show them; production refuses them."""

    def __init__(self):
        self.items = []

    def mark(self, kind, text):
        self.items.append((kind, text))
        return f'<mark class="tbc" title="To confirm before launch">{esc(text)}</mark>'


def attrs_of(raw):
    out = {}
    for k, v in re.findall(r'([a-z]+)(?:=("[^"]*"|\d+))?', raw or ''):
        out[k] = v.strip('"') if v else True
    return out


def fill_inline(s, site, marks):
    """Replace inline site-data tokens and owner notes inside running text."""
    def tok(m):
        key = m.group(1)
        val = site.get(key, '')
        if val:
            return esc(val)
        return marks.mark('site-data', KEY_LABEL.get(key, key))
    s = re.sub(r'\{\{(' + '|'.join(INLINE_KEYS) + r')\}\}', tok, s)
    s = OWNER.sub(lambda m: marks.mark(m.group(1).lower(), m.group(2).strip()), s)
    return s


def bold_ital(x):
    x = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', x)
    x = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', x)
    return x


def link_tag(text_html, url):
    url = safe_url(url)
    if url.startswith('https://'):
        return f'<a class="ext" href="{esc(url)}" rel="noopener">{text_html}<span class="vh"> (external link)</span></a>'
    return f'<a href="{esc(url)}">{text_html}</a>'


def inline(s, site=None, marks=None):
    """Inline Markdown (links, bold, italics) with typographic quotes. Tokens are filled when site and marks are given."""
    s = smart(s)
    out, last = [], 0
    for m in LINK.finditer(s):
        out.append(bold_ital(esc(s[last:m.start()])))
        out.append(link_tag(bold_ital(esc(m.group(1))), m.group(2)))
        last = m.end()
    out.append(bold_ital(esc(s[last:])))
    html_ = ''.join(out)
    if marks is not None:
        html_ = fill_inline(html_, site or {}, marks)
    return html_


_SITE = {}


def set_site(site):
    """Give plain() the site data so schema text carries the same filled values as the page."""
    _SITE.clear()
    _SITE.update(site or {})


def plain(s):
    s = LINK.sub(r'\1', s)
    s = re.sub(r'\{\{(' + '|'.join(INLINE_KEYS) + r')\}\}', lambda m: _SITE.get(m.group(1)) or KEY_LABEL.get(m.group(1), m.group(1)), s)
    s = OWNER.sub(lambda m: m.group(2).strip(), s)
    s = re.sub(r'\*\*|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)', '', s)
    return re.sub(r'\s+', ' ', smart(s)).strip()


_MD = _md.Markdown(extensions=['tables', 'sane_lists'], output_format='html')


def _table(m):
    """Wrap a table for small screens: explicit roles keep table semantics when rows stack, and every cell
    carries its column heading so the stacked layout still reads as a table."""
    t = m.group(0)
    heads = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<th(?:\s[^>]*)?>(.*?)</th>', t, re.S)]
    def row(rm):
        i = [-1]
        def cell(cm):
            i[0] += 1
            lab = heads[i[0]] if i[0] < len(heads) else ''
            return f'<td role="cell" data-label="{esc(lab)}"{cm.group(1)}>'
        return '<tr role="row">' + re.sub(r'<td([^>]*)>', cell, rm.group(1)) + '</tr>'
    t = re.sub(r'<tr>(.*?)</tr>', row, t, flags=re.S)
    t = t.replace('<table>', '<table role="table">').replace('<thead>', '<thead role="rowgroup">').replace('<tbody>', '<tbody role="rowgroup">')
    t = re.sub(r'<th(\s[^>]*)?>', lambda m: '<th role="columnheader"' + (m.group(1) or '') + '>', t)
    return f'<div class="tbl" tabindex="0" role="region" aria-label="Table">{t}</div>'


def block(md_text, site, marks, h3_ids=True):
    """Block Markdown to HTML: smart quotes, safe links, wrapped tables, inline tokens and owner notes."""
    text = smart(md_text)
    keep = {}

    def hold(m):
        k = f'⁣{len(keep)}⁣'
        keep[k] = m.group(0)
        return k
    text = re.sub(r'\{\{[^}]*\}\}', hold, text)
    _MD.reset()
    out = _MD.convert(text)
    for k, v in keep.items():
        out = out.replace(k, v)
    out = fill_inline(out, site, marks)

    def fix_link(m):
        url = html.unescape(m.group(1))
        inner = m.group(2)
        return link_tag(inner, url)
    out = re.sub(r'<a href="([^"]+)">(.*?)</a>', fix_link, out, flags=re.S)
    out = re.sub(r'<table>.*?</table>', _table, out, flags=re.S)
    if h3_ids:
        out = re.sub(r'<h3>(.*?)</h3>', lambda m: f'<h3 id="{slug(m.group(1))}">{m.group(1)}</h3>', out)
    return out
