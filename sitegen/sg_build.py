#!/usr/bin/env python3
"""LifeSpace Blinds static site build.

    python3 sg_build.py --target preview|staging|production

preview     relative links for the claude.ai review copy; fonts from jsDelivr; forms simulate sending
staging     production paths, every page noindex, owner placeholders shown as marks
production  refuses to build while any owner placeholder or empty site setting is left on a page
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_comp import (area_checker, call_cta, chooser, cta_band, cta_card, featured, form_a, form_band, map_card, post_card,
                     post_list, project_band, review_link, service_band, trade_band, trust, whatsapp)
from sg_data import (BUILD, CONTENT, ROOT, COUNTRY, CTA_BODY, D, FOOT_COMPANY, FOOT_HELP, GTM, NAV, area_index, load_pages,
                     load_site_data)
from sg_scenes import CAPTIONS, HALIFAX, INDIA, hour_css
from sg_text import Marks, attrs_of, block, esc, inline, plain, slug, smart

HERE = os.path.dirname(os.path.abspath(__file__))
TOKLINE = re.compile(r'^\s*(\{\{[A-Z_]+[^}]*\}\}\s*)+$')
TOK = re.compile(r'\{\{([A-Z_]+)([^}]*)\}\}')
IMG = re.compile(r'^\s*\{\{IMAGE:[^}]*\}\}\s*$')
BAND_TOKENS = {'FORM_SHORT', 'CTA_BOOK', 'CTA_SERVICE_REQUEST', 'CTA_TRADE_ACCOUNT', 'CTA_PROJECT_TEAM', 'CTA_REVIEW_LINK',
               'PROOF_REVIEWS', 'PROOF_PROJECTS', 'COUNTRY_CHOOSER'}
COMPONENTS = BAND_TOKENS | {'MAP', 'AREA_CHECKER', 'POST_LIST', 'FEATURED_POST', 'PROJECT_FILTERS', 'CTA_CALL', 'CTA_WHATSAPP', 'TRUST_STRIP'}
SWATCHES = ['dawn', 'day', 'four', 'mid', 'plat']
LATIN = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,'
         'U+2212,U+2215,U+FEFF,U+FFFD')
FONTS = [('Newsreader', 'newsreader-latin-400-normal.woff2', 400, 'normal', 'newsreader@5.0.18'),
         ('Newsreader', 'newsreader-latin-400-italic.woff2', 400, 'italic', 'newsreader@5.0.18'),
         ('Urbanist', 'urbanist-latin-400-normal.woff2', 400, 'normal', 'urbanist@5.0.18'),
         ('Urbanist', 'urbanist-latin-600-normal.woff2', 600, 'normal', 'urbanist@5.0.18'),
         ('Urbanist', 'urbanist-latin-700-normal.woff2', 700, 'normal', 'urbanist@5.0.18'),
         ('IBM Plex Mono', 'ibm-plex-mono-latin-400-normal.woff2', 400, 'normal', 'ibm-plex-mono@5.3.2')]
FONT_SRC = {f: f'{ROOT}/brand/fonts/{f}/' for f in ('newsreader', 'urbanist', 'ibm-plex-mono')}
MONTHS = 'january|february|march|april|may|june|july|august|september|october|november|december'


# ---------------------------------------------------------------- context
class Ctx:
    def __init__(self, page, site, target, posts, by_url, assets):
        self.page = page
        self.site = site
        self.target = target
        self.posts = posts
        self.by_url = by_url
        self.assets = assets
        self.cc = page.country if page.country in COUNTRY else 'global'
        self.marks = Marks()
        self.n = 0
        self.warm_used = False
        self.form_anchor_used = False
        self.has_form = bool(re.search(r'\{\{FORM_SHORT(?![^}]*variant="project")', page.body))
        self.has_project_form = bool(re.search(r'\{\{FORM_SHORT[^}]*variant="project"', page.body))
        self.faq = []
        self.toc = []
        self.listed = []
        self.alt = False

    def uid(self):
        self.n += 1
        return self.n

    def topic_swatch(self, cat_url):
        return SWATCHES[int(hashlib.md5(cat_url.encode()).hexdigest(), 16) % len(SWATCHES)]

    def fmt_date(self, d):
        if not d:
            return ''
        dt = datetime.date.fromisoformat(str(d))
        return f'{dt.strftime("%B")} {dt.day}, {dt.year}' if self.cc == 'ca' else f'{dt.day} {dt.strftime("%B")} {dt.year}'

    def next_bg(self):
        self.alt = not self.alt
        return ' alt' if self.alt else ''


# ---------------------------------------------------------------- body parsing
def parse_body(body):
    lines = body.split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith('# '))
    pre, secs, cur = [], [], None
    for line in lines[i + 1:]:
        if line.startswith('## '):
            cur = {'h2': line[3:].strip(), 'lines': []}
            secs.append(cur)
        elif cur is None:
            pre.append(line)
        else:
            cur['lines'].append(line)
    return pre, secs


def segments(lines):
    """Split lines into Markdown chunks and token lines; photo slots render nothing until there is a photo."""
    out, buf = [], []
    for line in lines:
        if IMG.match(line):
            continue
        if TOKLINE.match(line) and all(m.group(1) in COMPONENTS for m in TOK.finditer(line)):
            if buf:
                out.append(('md', '\n'.join(buf).strip()))
                buf = []
            out.append(('tok', [(m.group(1), attrs_of(m.group(2))) for m in TOK.finditer(line)]))
        else:
            buf.append(line)
    if buf and '\n'.join(buf).strip():
        out.append(('md', '\n'.join(buf).strip()))
    return [s for s in out if s[0] == 'tok' or s[1]]


def paragraphs(md):
    return [p.strip() for p in re.split(r'\n\s*\n', md) if p.strip()]


TIME_RE = re.compile(r'(\d{1,2}(:\d\d)?\s*(a\.m\.|p\.m\.))|\b(noon|midnight)\b|\b(' + MONTHS + r')\b', re.I)


def lead_label(p):
    m = re.match(r'^(?:-\s+)?\*\*([^*]+?)\*\*\s*(.*)$', p, re.S)
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def classify(h2, segs):
    md = '\n\n'.join(s[1] for s in segs if s[0] == 'md')
    if re.search(r'question|\bfaq', h2, re.I):
        return 'faq'
    if re.match(r'(areas|places) we serve', h2, re.I):
        return 'areas'
    paras = paragraphs(md)
    items = []
    for p in paras:
        if p.startswith('- ') and '\n- ' in p:
            items += [x.strip() for x in re.split(r'\n(?=- )', p)]
        else:
            items.append(p)
    labelled = [lead_label(p) for p in items]
    timed = [l for l, _ in labelled if l and TIME_RE.search(l) and '[' not in l]
    if len(timed) >= 2 and re.match(r'(a|an) (day|year|week|night)', h2, re.I):
        return 'timeline'
    rows = [l for l, _ in labelled if l and l.endswith(('.', '?')) and '[' not in l]
    if len(rows) >= 3 and len(rows) >= len(items) - 2:
        return 'rows'
    if len(paras) == 1 and paras[0].count('](') >= 3 and ' · ' in paras[0]:
        return 'chips'
    return 'prose'


def swatch_for(label):
    m = re.search(r'(\d{1,2})(?::\d\d)?\s*(a\.m\.|p\.m\.)', label)
    if m:
        h = int(m.group(1)) % 12 + (12 if m.group(2) == 'p.m.' else 0)
    elif re.search(r'\bnoon\b', label, re.I):
        h = 12
    elif re.search(r'\bmidnight\b', label, re.I):
        h = 0
    else:
        mm = re.search(MONTHS, label, re.I)
        if not mm:
            return 'day'
        mo = MONTHS.split('|').index(mm.group(0).lower())
        return ['plat', 'plat', 'dawn', 'dawn', 'dawn', 'four', 'four', 'four', 'day', 'day', 'mid', 'plat'][mo]
    if 4 <= h < 9:
        return 'dawn'
    if 9 <= h < 15:
        return 'day'
    if 15 <= h < 19:
        return 'four'
    return 'mid'


# ---------------------------------------------------------------- components inside sections
def inline_component(ctx, name, attrs):
    if name == 'MAP':
        return map_card(ctx, attrs.get('place') or ctx.page.place or '')
    if name == 'AREA_CHECKER':
        return area_checker(ctx)
    if name == 'POST_LIST':
        return post_list(ctx, attrs)
    if name == 'FEATURED_POST':
        return featured(ctx)
    if name == 'PROJECT_FILTERS':
        return '<p class="small">No projects match these choices yet.</p>'
    if name == 'CTA_CALL':
        return call_cta(ctx)
    if name == 'CTA_WHATSAPP':
        return '<div class="btnrow">' + whatsapp(ctx) + '</div>'
    if name == 'TRUST_STRIP':
        return ''
    if name in BAND_TOKENS:
        return band_component(ctx, name, attrs)
    raise ValueError('unknown inline token ' + name)


def band_component(ctx, name, attrs):
    if name == 'FORM_SHORT':
        return form_band(ctx, attrs.get('variant'))
    if name == 'CTA_BOOK':
        return cta_band(ctx, attrs.get('label'))
    if name == 'CTA_SERVICE_REQUEST':
        return service_band(ctx)
    if name == 'CTA_TRADE_ACCOUNT':
        return trade_band(ctx)
    if name == 'CTA_PROJECT_TEAM':
        return project_band(ctx)
    if name == 'CTA_REVIEW_LINK':
        return review_link(ctx)
    if name in ('PROOF_REVIEWS', 'PROOF_PROJECTS'):
        return ''
    if name == 'COUNTRY_CHOOSER':
        return f'<section class="band" aria-label="Choose your country"><div class="wrap">{chooser(ctx, second=True)}</div></section>'
    raise ValueError('unknown band token ' + name)


# ---------------------------------------------------------------- section renderers
def md_html(ctx, md):
    return block(md, ctx.site, ctx.marks)


def h2_html(ctx, h2, sid):
    return f'<h2 id="{sid}">{inline(h2, ctx.site, ctx.marks)}</h2>'


def render_parts(ctx, parts):
    """Render a mix of Markdown and in-section tokens."""
    out = []
    for kind, val in parts:
        if kind == 'md':
            out.append(md_html(ctx, val))
        else:
            out.append(''.join(inline_component(ctx, n, a) for n, a in val))
    return ''.join(out)


def sec_faq(ctx, h2, segs, sid):
    md = '\n'.join(s[1] for s in segs if s[0] == 'md')
    qs = re.split(r'^### ', md, flags=re.M)
    intro = qs[0].strip()
    items = []
    for q in qs[1:]:
        qq, _, a = q.partition('\n')
        a = a.strip()
        ctx.faq.append((plain(qq), plain_answer(a)))
        items.append(f'<details class="qa"><summary><h3>{inline(qq.strip(), ctx.site, ctx.marks)}</h3></summary><div class="a">{md_html(ctx, a)}</div></details>')
    extra = render_parts(ctx, [s for s in segs if s[0] == 'tok'])
    intro_h = md_html(ctx, intro) if intro else ''
    return (f'<section class="sec{ctx.next_bg()}" aria-labelledby="{sid}"><div class="wrap fq"><div class="sh">{h2_html(ctx, h2, sid)}{intro_h}</div>'
            f'<div>{"".join(items)}{extra}</div></div></section>')


def plain_answer(md):
    t = re.sub(r'^\s*[-*]\s+', '', md, flags=re.M)
    t = re.sub(r'^\s*\d+\.\s+', '', t, flags=re.M)
    t = re.sub(r'^\|.*\|$', '', t, flags=re.M)
    return plain(t)


def sec_timeline(ctx, h2, segs, sid):
    md = '\n\n'.join(s[1] for s in segs if s[0] == 'md')
    intro, items, outro = [], [], []
    for p in paragraphs(md):
        l, rest = lead_label(p)
        if l and TIME_RE.search(l):
            items.append((l.rstrip('.'), rest))
        elif items:
            outro.append(p)
        else:
            intro.append(p)
    lis = []
    for l, rest in items:
        t, _, ctxt = l.partition(', ')
        sw = swatch_for(l)
        ctxt = ctxt[:1].upper() + ctxt[1:] if ctxt else ''
        lis.append(f'<li><div><p class="tt">{inline(t)}</p>' + (f'<p class="ts"><span class="sw sw-{sw}" aria-hidden="true"></span>{inline(ctxt)}</p>' if ctxt else
                   f'<p class="ts"><span class="sw sw-{sw}" aria-hidden="true"></span></p>') + f'</div><p>{inline(rest, ctx.site, ctx.marks)}</p></li>')
    intro_h = ''.join(f'<p class="small">{inline(p, ctx.site, ctx.marks)}</p>' for p in intro)
    outro_h = ''.join(f'<p class="brief">{inline(p, ctx.site, ctx.marks)}</p>' for p in outro)
    extra = render_parts(ctx, [s for s in segs if s[0] == 'tok'])
    return (f'<section class="sec{ctx.next_bg()}" aria-labelledby="{sid}"><div class="wrap dg"><div class="sh">{h2_html(ctx, h2, sid)}{intro_h}</div>'
            f'<div><ol class="tline">{"".join(lis)}</ol>{outro_h}{extra}</div></div></section>')


def sec_rows(ctx, h2, segs, sid):
    md = '\n\n'.join(s[1] for s in segs if s[0] == 'md')
    intro, rows, outro = [], [], []
    for p in paragraphs(md):
        chunks = [x.strip() for x in re.split(r'\n(?=- )', p)] if p.startswith('- ') else [p]
        for c in chunks:
            l, rest = lead_label(c)
            if l and l.endswith(('.', '?')) and '[' not in l:
                rows.append((l.rstrip('.'), rest))
            elif rows:
                outro.append(c)
            else:
                intro.append(c)
    dl = ''.join(f'<div><dt>{inline(l)}</dt><dd>{inline(r, ctx.site, ctx.marks)}</dd></div>' for l, r in rows)
    intro_h = md_html(ctx, '\n\n'.join(intro)) if intro else ''
    outro_h = f'<div class="prose after">{md_html(ctx, chr(10).join(outro))}</div>' if outro else ''
    extra = render_parts(ctx, [s for s in segs if s[0] == 'tok'])
    return (f'<section class="sec{ctx.next_bg()}" aria-labelledby="{sid}"><div class="wrap"><div class="sh">{h2_html(ctx, h2, sid)}{intro_h}</div>'
            f'<dl class="atl">{dl}</dl>{outro_h}{extra}</div></section>')


def sec_areas(ctx, h2, segs, sid):
    groups, other, toks = [], [], []
    for kind, val in segs:
        if kind == 'tok':
            toks.append((kind, val))
            continue
        for p in paragraphs(val):
            m = re.match(r'^\*\*([^*]+?):\*\*\s*(.+)$', p, re.S)
            if m:
                groups.append((m.group(1), m.group(2).strip()))
            else:
                other.append(p)
    g = ''.join(f'<div><h3>{inline(l)}</h3><p>{inline(t, ctx.site, ctx.marks)}</p></div>' for l, t in groups)
    o = f'<div class="prose">{md_html(ctx, chr(10).join(other))}</div>' if other else ''
    extra = render_parts(ctx, toks)
    return (f'<section class="sec{ctx.next_bg()}" aria-labelledby="{sid}"><div class="wrap"><div class="sh">{h2_html(ctx, h2, sid)}</div>'
            f'<div class="areas">{g}</div>{o}{extra}</div></section>')


def sec_chips(ctx, h2, segs, sid):
    md = '\n\n'.join(s[1] for s in segs if s[0] == 'md')
    links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', md)
    lis = ''.join(f'<li><a href="{esc(u)}">{inline(t)}</a></li>' for t, u in links)
    extra = render_parts(ctx, [s for s in segs if s[0] == 'tok'])
    return (f'<section class="sec tight{ctx.next_bg()}" aria-labelledby="{sid}"><div class="wrap"><h2 class="h2s" id="{sid}">{inline(h2)}</h2>'
            f'<ul class="chips">{lis}</ul>{extra}</div></section>')


def sec_prose(ctx, h2, segs, sid, narrow=False):
    body = render_parts(ctx, segs)
    wide = any(s[0] == 'tok' and any(n in ('POST_LIST', 'AREA_CHECKER', 'FEATURED_POST') for n, _ in s[1]) for s in segs)
    callout = re.match(r'the short answer', h2, re.I)
    cls = ' short-s' if callout else ''
    if narrow or wide:
        return (f'<section class="sec{ctx.next_bg()}{cls}" aria-labelledby="{sid}"><div class="wrap"><div class="sh">{h2_html(ctx, h2, sid)}</div>'
                f'<div class="prose{" wide" if wide else ""}">{body}</div></div></section>')
    return (f'<section class="sec{ctx.next_bg()}{cls}" aria-labelledby="{sid}"><div class="wrap sg"><div class="sh">{h2_html(ctx, h2, sid)}</div>'
            f'<div class="prose">{body}</div></div></section>')


def render_sections(ctx, secs, narrow=False):
    out = []
    used = set()
    for sec in secs:
        segs = segments(sec['lines'])
        sid = slug(sec['h2']) or f's{ctx.uid()}'
        while sid in used:
            sid += '-2'
        used.add(sid)
        # band tokens split a section: content before, the band, then the rest without a heading
        before, after_bands = [], []
        cur = before
        for s in segs:
            if s[0] == 'tok' and any(n in BAND_TOKENS for n, _ in s[1]):
                after_bands.append(('band', s[1]))
                cur = []
                after_bands.append(('rest', cur))
            else:
                cur.append(s)
        kind = classify(sec['h2'], before)
        if kind == 'faq':
            out.append(sec_faq(ctx, sec['h2'], before, sid))
        elif kind == 'timeline':
            out.append(sec_timeline(ctx, sec['h2'], before, sid))
        elif kind == 'rows':
            out.append(sec_rows(ctx, sec['h2'], before, sid))
        elif kind == 'areas':
            out.append(sec_areas(ctx, sec['h2'], before, sid))
        elif kind == 'chips':
            out.append(sec_chips(ctx, sec['h2'], before, sid))
        else:
            out.append(sec_prose(ctx, sec['h2'], before, sid, narrow))
        for kind2, val in after_bands:
            if kind2 == 'band':
                for n, a in val:
                    if n in BAND_TOKENS:
                        out.append(band_component(ctx, n, a))
                    else:
                        out.append(f'<div class="wrap">{inline_component(ctx, n, a)}</div>')
            elif val:
                out.append(f'<section class="sec{ctx.next_bg()}"><div class="wrap"><div class="prose">{render_parts(ctx, val)}</div></div></section>')
    return ''.join(out)


# ---------------------------------------------------------------- page heroes
def crumbs_list(ctx):
    pg = ctx.page
    if pg.type == 'global-home':
        return []
    if pg.fm.get('breadcrumb'):
        out = [tuple(x.split('|')) for x in pg.fm['breadcrumb']]
        if out and out[0][1] != '/':
            out.insert(0, ('Home', '/'))
        return out
    if pg.country == 'global':
        return [('Home', '/'), (smart(pg.h1), pg.url)]
    cfg = COUNTRY[pg.country]
    if pg.type == 'country-home':
        return [('Home', '/'), (cfg['name'], pg.url)]
    if pg.type == 'blog':
        cl, cu = pg.fm['category'].split('|')
        return [('Home', '/'), (cfg['name'], cfg['base']), ('Advice', cfg['base'] + 'blog/'), (cl, cu), (smart(pg.h1), pg.url)]
    return [('Home', '/'), (cfg['name'], cfg['base']), (smart(pg.h1), pg.url)]


def crumbs_html(ctx):
    items = crumbs_list(ctx)
    if not items:
        return ''
    lis = []
    for i, (label, url) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{esc(smart(label))}</li>')
        else:
            lis.append(f'<li><a href="{esc(url)}">{esc(smart(label))}</a></li>')
    return f'<nav class="crumb" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


def eyebrow(ctx):
    pg = ctx.page
    if pg.type.startswith('location-') and pg.region and pg.type not in ('location-province', 'location-state'):
        return f'<p class="stamp">{esc(dict(COUNTRY[pg.country]["regions"])[pg.region])}</p>'
    if pg.type in ('location-province', 'location-state'):
        return f'<p class="stamp">LifeSpace {esc(COUNTRY[pg.country]["name"])}</p>'
    if pg.type in ('product', 'product-hub'):
        return f'<p class="stamp">{esc(COUNTRY[pg.country]["nav_products"])}</p>'
    if pg.type in ('blog-home', 'blog-category'):
        return '<p class="stamp">Advice</p>'
    return ''


def hero(ctx, pre):
    pg = ctx.page
    segs = segments(pre)
    intro, toks, rest = [], [], []
    stage = 0
    for s in segs:
        if stage == 0 and s[0] == 'md':
            intro.append(s[1])
        elif stage in (0, 1) and s[0] == 'tok':
            toks += s[1]
            stage = 1
        else:
            stage = 2
            rest.append(s)
    names = [n for n, _ in toks]
    attrs = {n: a for n, a in toks}
    lede = md_html(ctx, '\n\n'.join(intro)) if intro else ''
    side = ''
    if 'FORM_SHORT' in names:
        side = form_a(ctx)
        if 'CTA_CALL' in names:
            side += call_cta(ctx)
    elif 'AREA_CHECKER' in names:
        side = area_checker(ctx)
    elif 'FEATURED_POST' in names:
        side = featured(ctx)
    elif 'CTA_BOOK' in names:
        label = attrs['CTA_BOOK'].get('label')
        side = cta_card(ctx, wa='CTA_WHATSAPP' in names, project='CTA_PROJECT_TEAM' in names, label=label)
    one = ' one' if not side else ''
    h1 = esc(smart(pg.h1))
    if '1980' in h1 and not ctx.site.get('founding_year'):
        ctx.marks.items.append(('fact', 'founding year 1980 in the heading'))
        h1 = h1.replace('since 1980', '<span class="confirm" title="Founding year to confirm before launch">since 1980</span>')
    h = (f'<section class="ph" aria-labelledby="h1"><div class="wrap">{crumbs_html(ctx)}<div class="ph-g{one}"><div>{eyebrow(ctx)}'
         f'<h1 id="h1">{h1}</h1><div class="lede-x" id="lede">{lede}</div></div>'
         + (f'<div class="ph-side">{side}</div>' if side else '') + '</div></div></section>')
    if 'TRUST_STRIP' in names:
        h += trust(ctx)
    if rest:
        h += f'<section class="sec"><div class="wrap"><div class="prose">{render_parts(ctx, rest)}</div></div></section>'
    return h


# ---------------------------------------------------------------- templates
def tpl_generic(ctx):
    pre, secs = parse_body(ctx.page.body)
    narrow = ctx.page.type in ('global-legal',)
    return hero(ctx, pre) + render_sections(ctx, secs, narrow)


def tpl_post(ctx):
    pg = ctx.page
    pre, secs = parse_body(pg.body)
    cl, cu = pg.fm['category'].split('|')
    author = pg.fm.get('author', '')
    reviewer = pg.fm.get('reviewed_by', '')
    # Until real people are named, posts are credited to LifeSpace Blinds and carry no reviewer line (launch rule, 18 Dec 2026)
    if not author or '{{' in author:
        author = ctx.site.get('default_author') or 'LifeSpace Blinds'
    if reviewer and '{{' in reviewer:
        reviewer = ctx.site.get('default_reviewer') or ''
    a_html = inline(author, ctx.site, ctx.marks)
    r_html = inline(reviewer, ctx.site, ctx.marks) if reviewer else ''
    rt = str(pg.fm.get('reading_time', '')).replace(' min', '')
    pub = str(pg.fm.get('published', ''))
    meta = (f'<p class="meta"><span>By {a_html}</span>' + (f'<span>Reviewed by {r_html}</span>' if r_html else '') +
            (f'<span>Published <time datetime="{pub}">{esc(ctx.fmt_date(pub))}</time></span>' if pub else '') +
            (f'<span>Updated <time datetime="{pg.updated}">{esc(ctx.fmt_date(pg.updated))}</time></span>' if str(pg.updated) != pub else '') +
            f'<span>{rt} min read</span></p>')
    head = (f'<section class="ph post-h" aria-labelledby="h1"><div class="wrap">{crumbs_html(ctx)}<p class="stamp"><a href="{esc(cu)}">{esc(cl)}</a></p>'
            f'<h1 id="h1">{esc(smart(pg.h1))}</h1>{meta}</div></section>')
    body = []
    pre_segs = segments(pre)
    for kind, val in pre_segs:
        if kind == 'md':
            for p in paragraphs(val):
                if p.startswith('**The short answer'):
                    body.append(f'<div class="short" id="lede">{md_html(ctx, p)}</div>')
                else:
                    body.append(md_html(ctx, p))
        else:
            body.append(''.join(band_component(ctx, n, a) if n in BAND_TOKENS else inline_component(ctx, n, a) for n, a in val))
    for sec in secs:
        segs = segments(sec['lines'])
        sid = slug(sec['h2'])
        if re.search(r'question|\bfaq', sec['h2'], re.I):
            md = '\n'.join(s[1] for s in segs if s[0] == 'md')
            qs = re.split(r'^### ', md, flags=re.M)
            items = []
            for q in qs[1:]:
                qq, _, ans = q.partition('\n')
                ans = ans.strip()
                ctx.faq.append((plain(qq), plain_answer(ans)))
                items.append(f'<details class="qa"><summary><h3>{inline(qq.strip(), ctx.site, ctx.marks)}</h3></summary><div class="a">{md_html(ctx, ans)}</div></details>')
            ctx.toc.append((sid, plain(sec['h2'])))
            body.append(f'<h2 id="{sid}">{inline(sec["h2"])}</h2><div class="faq">{"".join(items)}</div>')
            for s in segs:
                if s[0] == 'tok':
                    body.append(''.join(band_component(ctx, n, a) if n in BAND_TOKENS else inline_component(ctx, n, a) for n, a in s[1]))
            continue
        if re.match(r'keep reading', sec['h2'], re.I):
            md = '\n'.join(s[1] for s in segs if s[0] == 'md')
            cards = []
            for t, u in re.findall(r'\[([^\]]+)\]\((/[^)\s]+)\)', md):
                p2 = ctx.by_url.get(u)
                cards.append(post_card(ctx, p2) if p2 and p2.type == 'blog' else f'<article class="pc"><h3><a href="{esc(u)}">{inline(t)}</a></h3></article>')
            body.append(f'<h2 id="{sid}">{inline(sec["h2"])}</h2><div class="pcards kr">{"".join(cards)}</div>')
            for s in segs:
                if s[0] == 'tok':
                    body.append(''.join(band_component(ctx, n, a) if n in BAND_TOKENS else inline_component(ctx, n, a) for n, a in s[1]))
            continue
        ctx.toc.append((sid, plain(sec['h2'])))
        body.append(f'<h2 id="{sid}">{inline(sec["h2"], ctx.site, ctx.marks)}</h2>')
        for kind, val in segs:
            if kind == 'md':
                body.append(md_html(ctx, val))
            else:
                body.append(''.join(band_component(ctx, n, a) if n in BAND_TOKENS else inline_component(ctx, n, a) for n, a in val))
    toc = ''.join(f'<li><a href="#{sid}">{esc(t)}</a></li>' for sid, t in ctx.toc)
    return (head + f'<div class="wrap art"><article class="prose post" aria-labelledby="h1">{"".join(body)}</article>'
            f'<nav class="toc" aria-label="On this page"><p>On this page</p><ol>{toc}</ol></nav></div>')


def tpl_global_home(ctx):
    pg = ctx.page
    pre, secs = parse_body(pg.body)
    segs = segments(pre)
    intro = [s[1] for s in segs if s[0] == 'md']
    text = '\n'.join(l for l in '\n\n'.join(intro).split('\n') if not l.lstrip().startswith('- '))
    lede = md_html(ctx, text)
    tiles = ''.join(f'<div class="hr hr-{c}"><span class="t">{t}</span><span class="w">{w}</span></div>'
                    for c, t, w in (('dawn', '05:30', 'Dawn'), ('day', '12:00', 'Daylight'), ('four', '16:00', 'Four O’Clock'), ('mid', '21:00', 'Midnight')))
    h = (f'<section class="ph gh" aria-labelledby="h1"><div class="wrap"><div class="ph-g"><div><p class="stamp">Family-run · Canada and India</p>'
         f'<h1 id="h1">{esc(smart(pg.h1))}</h1><div class="lede-x" id="lede">{lede}</div></div>'
         f'<div class="hrs" aria-hidden="true">{tiles}</div></div>{chooser(ctx)}</div></section>')
    return h + render_sections(ctx, secs)


# ---------------------------------------------------------------- country home (the approved Canada design, shared with India)
EXAMPLE_PLAN = {
    'ca': (('Room', 'Nursery, east window'), ('The hour', '5:30 a.m., late June'), ('We recommend', 'Blackout roller shade in aluminum side channels'),
           ('Lift', 'Cordless'), ('Why', 'No gap at the edges for daylight to slip through, and no cords within reach of the crib.'), ('Nursery', 'Blackout', 'Cordless')),
    'in': (('Room', 'Living room, west glass'), ('The hour', '3:00 p.m., July'), ('We recommend', 'Zebra blind in a polyester fabric that resists fungus'),
           ('Lift', 'Chain, or a battery motor'), ('Why', 'Dial the afternoon sun down without closing the room up, through every monsoon.'), ('Living room', 'Zebra', 'Monsoon')),
}
TRADE_COLS = [('Specification support', 'Fabric data, CAD details and openness guidance for submittals.'),
              ('Special requirements', 'Oversized spans, side channels and building-control integration.'),
              ('Fitting logistics', 'Sequenced to your site schedule, floor by floor.')]


def tpl_country_home(ctx):
    pg = ctx.page
    cc = ctx.cc
    cfg = COUNTRY[cc]
    pre, secs = parse_body(pg.body)
    intro = ' '.join(l for l in pre if l.strip() and not l.strip().startswith('{{'))
    radios, caps = [], []
    for hid, t, name, cap in CAPTIONS[cc]:
        chk = ' checked' if hid == 'h16' else ''
        radios.append(f'<input type="radio" name="hour" id="{hid}" value="{t}"{chk}><label for="{hid}">{t} <b>{name}</b></label>')
        caps.append(f'<p class="c{hid[1:]}"><span class="stamp">{t} · {"Four O’Clock" if name == "Four" else name}</span>{esc(cap)}</p>')
    wa = whatsapp(ctx) if cc == 'in' else call_link_inline(ctx)
    eyebrow_txt = 'Family-run · Halifax, Nova Scotia' if cc == 'ca' else 'Family-run · Kerala, Tamil Nadu and Karnataka'
    trade_link = cfg['base'] + 'trade/'
    out = [f'''<section class="hero" aria-labelledby="h1"><div class="wrap">{crumbs_html(ctx)}<div class="hero-g"><div>
<p class="stamp">{eyebrow_txt}</p><h1 id="h1">{esc(smart(pg.h1))}</h1><p class="lede" id="lede">{inline(intro, ctx.site, ctx.marks)}</p>
<div class="cta-row"><a class="btn btn-w" href="#arrange" data-cta="hero">Arrange a Light Study</a>{wa}<a class="go" href="{trade_link}">For architects and designers</a></div>
<p class="small reassure">There’s no charge for the Light Study, and nothing is made until you approve your plan.</p>
<p class="local" id="local" data-nosnippet><span id="local-t">Every community we visit has its own page, with the neighbourhoods we cover.</span> <a id="local-a" href="#where">Find yours</a></p>
</div><figure class="hour" data-scene="{cc}"><div class="scene">{HALIFAX if cc == 'ca' else INDIA}</div>
<fieldset class="hours"><legend class="vh">Show the window at</legend>{"".join(radios)}</fieldset>
<figcaption class="hcap" aria-live="polite">{"".join(caps)}</figcaption></figure></div></div></section>''']
    ctx.warm_used = True
    out.append(trust(ctx))
    for sec in secs:
        h2 = sec['h2']
        segs = segments(sec['lines'])
        md = '\n\n'.join(s[1] for s in segs if s[0] == 'md')
        toks = [x for s in segs if s[0] == 'tok' for x in s[1]]
        sid = slug(h2)
        if h2.startswith('Start with'):
            out.append(home_start(ctx, h2, md, sid))
        elif h2.startswith('A day at'):
            out.append(sec_timeline(ctx, h2, segs, sid).replace('<div class="sh">', '<div class="sh">', 1))
        elif h2 == 'The Light Study':
            out.append(home_light(ctx, h2, md, sid))
        elif h2.startswith(('Built for', 'Made for')):
            out.append(sec_rows(ctx, h2, segs, sid))
        elif h2.startswith('A family studio'):
            out.append(home_family(ctx, h2, md, sid))
        elif h2 == 'What we make':
            out.append(home_make(ctx, h2, md, sid))
        elif h2 == 'Where we work':
            out.append(home_where(ctx, h2, md, sid))
        elif h2.startswith('For architects'):
            out.append(home_trade(ctx, h2, md, sid))
        elif h2 == 'Ideas and advice':
            out.append(home_ideas(ctx, h2, md, sid))
        elif re.search(r'question', h2, re.I):
            out.append(sec_faq(ctx, h2, [s for s in segs if s[0] == 'md'], sid))
        else:
            out.append(sec_prose(ctx, h2, [s for s in segs if s[0] == 'md'], sid))
        for n, a in toks:
            if n in BAND_TOKENS:
                out.append(band_component(ctx, n, a))
    return ''.join(out)


def call_link_inline(ctx):
    phone = ctx.site.get('PHONE_CA', '')
    if not phone:
        return ''
    tel = re.sub(r'[^0-9+]', '', phone)
    return f'<a class="go" href="tel:{tel}" data-call>Call {esc(phone)}</a>'


def home_start(ctx, h2, md, sid):
    cols = []
    groups = {}
    for p in paragraphs(md):
        m = re.match(r'\*\*(.+?)\.\*\*\s*(.*)', p, re.S)
        if m:
            groups[m.group(1)] = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', m.group(2))
    for label, links in groups.items():
        if label == 'By product':
            cc = ctx.cc
            extra = ([('Roller shades', '/ca-en/roller-blinds/'), ('Wood blinds', '/ca-en/wood-blinds/'), ('Plantation shutters', '/ca-en/shutters/'),
                      ('Roman shades', '/ca-en/roman-shades/'), ('Sheer shades', '/ca-en/sheer-shades/')] if cc == 'ca' else
                     [('Roller blinds', '/in-en/roller-blinds/'), ('Wooden blinds', '/in-en/wooden-blinds/'), ('Roman blinds', '/in-en/roman-blinds/'),
                      ('Honeycomb blinds', '/in-en/honeycomb-blinds/'), ('Bamboo and chick blinds', '/in-en/bamboo-chick-blinds/')])
            links = links + extra
        lis = ''.join(f'<li><a href="{esc(u)}">{inline(t)}</a></li>' for t, u in links)
        cols.append(f'<div><h3>{esc(label)}</h3><ul class="lk">{lis}</ul></div>')
    return (f'<section class="band day" aria-labelledby="{sid}"><div class="wrap"><div class="sh"><h2 id="{sid}">{inline(h2)}</h2></div>'
            f'<div class="st3">{"".join(cols)}</div></div></section>')


def home_light(ctx, h2, md, sid):
    paras = paragraphs(md)
    intro = paras[0]
    steps = re.findall(r'^\d+\. \*\*(.+?)\*\*(.*)$', md, re.M)
    links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', paras[-1])
    st = ''.join(f'<li><p><strong>{inline(t)}</strong> {inline(r.strip(), ctx.site, ctx.marks)}</p></li>' for t, r in steps)
    lk = ''.join(f'<a class="go" href="{esc(u)}">{inline(t)}</a>' for t, u in links)
    ex = EXAMPLE_PLAN[ctx.cc]
    dl = ''.join(f'<dt>{esc(a)}</dt><dd>{esc(b)}</dd>' for a, b in ex[:5])
    tags = ''.join(f'<span>{esc(t)}</span>' for t in ex[5])
    return f'''<section class="band dawn" id="light-study" aria-labelledby="{sid}"><div class="wrap lsg">
<div><div class="sh"><h2 id="{sid}">{inline(h2)}</h2><p class="lede">{inline(intro)}</p></div><ol class="steps">{st}</ol>
<div class="ls-links"><a class="btn btn-p" href="#arrange" data-cta="light-study">Arrange a Light Study</a>{lk}</div></div>
<aside class="plan" aria-labelledby="plan-h"><p class="ph2"><span>Light Plan</span><span>Example</span></p>
<h3 id="plan-h">Your Light Plan, room by room, before anything is made.</h3><dl>{dl}</dl><div class="tags">{tags}</div>
<p class="note">An example of one page. Your plan covers every window, and nothing is made until you approve it.</p></aside></div></section>'''


def home_family(ctx, h2, md, sid):
    paras = paragraphs(md)
    first = inline(paras[0], ctx.site, ctx.marks)
    if not ctx.site.get('founding_year'):
        first = first.replace('since 1980', ctx.marks.mark('fact', 'since 1980'))
    rest = []
    for p in paras[1:]:
        links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', p)
        if len(links) == 1 and re.fullmatch(r'\[[^\]]+\]\([^)]+\)', p.strip()):
            rest.append(f'<a class="go" href="{esc(links[0][1])}">{inline(links[0][0])}</a>')
        else:
            rest.append(f'<p>{inline(p, ctx.site, ctx.marks)}</p>')
    return (f'<section class="band day" aria-labelledby="{sid}"><div class="wrap fg"><div class="sh"><h2 id="{sid}">{inline(h2)}</h2></div>'
            f'<div><p class="fam-t">{first}</p>{"".join(rest)}</div></div></section>')


def home_make(ctx, h2, md, sid):
    cols = []
    for p in paragraphs(md):
        m = re.match(r'\*\*(.+?):\*\*\s*(.*)', p, re.S)
        if m:
            links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', m.group(2))
            lis = ''.join(f'<li><a href="{esc(u)}">{inline(t[:1].upper() + t[1:])}</a></li>' for t, u in links)
            cols.append(f'<div><h3>{inline(m.group(1))}</h3><ul class="lk">{lis}</ul></div>')
    cfg = COUNTRY[ctx.cc]
    return (f'<section class="band" aria-labelledby="{sid}"><div class="wrap"><div class="sh"><h2 id="{sid}">{inline(h2)}</h2></div>'
            f'<div class="mk">{"".join(cols)}</div><p class="more-row"><a class="go" href="{cfg["base"]}blinds/">{esc(cfg["all_products"])}</a></p></div></section>')


def home_where(ctx, h2, md, sid):
    cfg = COUNTRY[ctx.cc]
    intro = [p for p in paragraphs(md) if not p.startswith('- ')]
    cards = []
    for line in md.splitlines():
        m = re.match(r'- \*\*\[(.+?)\]\((.+?)\):\*\*\s*(.*)', line.strip())
        if m:
            links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', m.group(3))
            region = m.group(2).strip('/').split('/')[-1]
            total = sum(1 for p in ctx.all_pages if p.region == region and p.type.startswith('location-') and p.type not in ('location-province', 'location-state') and p.country == ctx.cc)
            more = total - len(links)
            lis = ''.join(f'<li><a href="{esc(u)}">{inline(t)}</a></li>' for t, u in links)
            mtxt = f'and {more} more communities' if ctx.cc == 'ca' else f'and {more} more places'
            cards.append(f'<div><h3><a href="{esc(m.group(2))}">{inline(m.group(1))}</a></h3><ul>{lis}</ul><p class="more"><a class="go" href="{esc(m.group(2))}">{mtxt}</a></p></div>')
    allg = []
    for code, name in cfg['regions']:
        locs = sorted([p for p in ctx.all_pages if p.country == ctx.cc and p.region == code and p.type.startswith('location-') and p.type not in ('location-province', 'location-state')],
                      key=lambda p: (p.place or p.h1).lower())
        lis = ''.join(f'<li><a href="{p.url}">{esc(smart(re.sub(r",.*$", "", p.place or p.h1)))}</a></li>' for p in locs)
        allg.append(f'<div><h3>{esc(name)}</h3><ul>{lis}</ul></div>')
    n_all = sum(1 for p in ctx.all_pages if p.country == ctx.cc and p.type.startswith('location-') and p.type not in ('location-province', 'location-state'))
    intro_h = ''.join(f'<p class="lede">{inline(p, ctx.site, ctx.marks)}</p>' for p in intro)
    label = 'Every community with its own page' if ctx.cc == 'ca' else 'Every place with its own page'
    return (f'<section class="band day" id="where" aria-labelledby="{sid}"><div class="wrap"><div class="sh"><h2 id="{sid}">{inline(h2)}</h2>{intro_h}</div>'
            f'<div class="pv pv{len(cards)}">{"".join(cards)}</div>{area_checker(ctx)}'
            f'<details class="all" id="all-places"><summary class="chev">{label} ({n_all})</summary><div class="all-g all{len(allg)}">{"".join(allg)}</div></details></div></section>')


def home_trade(ctx, h2, md, sid):
    para = paragraphs(md)[0]
    cols = ''.join(f'<div><p class="n">0{i}</p><h3>{esc(t)}</h3><p>{esc(x)}</p></div>' for i, (t, x) in enumerate(TRADE_COLS, 1))
    cfg = COUNTRY[ctx.cc]
    return (f'<section class="band mid" id="trade" aria-labelledby="{sid}"><div class="wrap">{logo("tlogo")}'
            f'<div class="tg"><div><div class="rule"></div><h2 id="{sid}">{inline(h2)}</h2></div><p>{inline(para, ctx.site, ctx.marks)}</p></div>'
            f'<div class="tc">{cols}</div><div class="tlinks"><a class="btn btn-o" href="{cfg["base"]}trade/">Our trade program</a>'
            f'<a class="go" href="{cfg["base"]}commercial/">Commercial projects</a></div></div></section>')


def home_ideas(ctx, h2, md, sid):
    cards = []
    for t, u in re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', md):
        p = ctx.by_url.get(u)
        if p:
            cards.append(post_card(ctx, p))
    cfg = COUNTRY[ctx.cc]
    more = 'All advice for Atlantic Canadian homes' if ctx.cc == 'ca' else 'All advice for South Indian homes'
    return (f'<section class="band" aria-labelledby="{sid}"><div class="wrap"><div class="sh"><h2 id="{sid}">{inline(h2)}</h2></div>'
            f'<div class="pcards c4">{"".join(cards)}</div><p class="more-row"><a class="go" href="{cfg["base"]}blog/">{more}</a></p></div></section>')


# ---------------------------------------------------------------- logo
def wordmark():
    s = open(f'{ROOT}/brand/logos/lifespace-horizontal.svg', encoding='utf-8').read()
    return re.search(r'<path d="([^"]+)"', s).group(1)


LOGO_SYMBOL = ('<symbol id="lg" viewBox="0 0 367 84"><rect width="84" height="84" fill="#FFFFFF"/>'
               '<rect x="2.5" y="2.5" width="79" height="9" fill="#34495E"/><rect x="2.5" y="11.5" width="79" height="54" fill="#BDC3C7"/>'
               '<rect x="69" y="11.5" width="1.5" height="50.76" fill="#FFFFFF"/><g fill="currentColor"><rect width="84" height="2.5"/>'
               '<rect y="81.5" width="84" height="2.5"/><rect width="2.5" height="84"/><rect x="81.5" width="2.5" height="84"/>'
               f'<path d="{wordmark()}"/></g></symbol>')


def logo(cls='logo'):
    return f'<svg class="{cls}" viewBox="0 0 367 84" aria-hidden="true" focusable="false"><use href="#lg"/></svg>'


# ---------------------------------------------------------------- header and footer
def partner_url(ctx, other):
    hl = ctx.page.fm.get('hreflang') or {}
    code = 'en-IN' if other == 'in' else 'en-CA'
    return hl.get(code) or COUNTRY[other]['base']


def header(ctx):
    cc = ctx.cc
    if cc == 'global':
        nav = ('<li><a href="/ca-en/" hreflang="en-CA" data-country="ca">Canada</a></li><li><a href="/in-en/" hreflang="en-IN" data-country="in">India</a></li>'
               '<li><a href="/about/">About</a></li>')
        right = '<a class="btn btn-p hd-cta" href="/#choose" data-cta="header">Choose your country</a>'
        return (f'<header class="hd" id="top"><div class="wrap hd-in"><a class="brand" href="/" aria-label="LifeSpace Blinds, home">{logo()}</a>'
                f'<nav class="nav gnav" aria-label="Main"><ul class="nav-l">{nav}</ul></nav><div class="hd-r">{right}</div></div></header>')
    cfg = COUNTRY[cc]
    base = cfg['base']
    cols = []
    for g, items in cfg['menu']:
        lis = ''.join(f'<li><a href="{base}{s}/">{esc(t)}</a></li>' for t, s in items)
        extra = f'<p class="mg-all"><a class="go" href="{base}blinds/">{esc(cfg["all_products"])}</a></p>' if g == 'For business' else ''
        cols.append(f'<div><p class="mg-h">{esc(g)}</p><ul>{lis}</ul>{extra}</div>')
    cta_href = '#arrange' if ctx.has_form else base + 'light-study/'
    cols.append('<div class="mg-cta"><p>Not sure where to start?</p><p class="small">A design consultant visits at the hour that matters, measures every window and holds fabrics to your light.</p>'
                f'<a class="btn btn-p" href="{cta_href}" data-cta="menu">Arrange a Light Study</a></div>')
    mega = f'<div class="mega-p"><div class="wrap mega-g mg{len(cfg["menu"])}">{"".join(cols)}</div></div>'
    items = [f'<li><details class="dd mega"><summary class="chev">{esc(cfg["nav_products"])}</summary>{mega}</details></li>']
    items += [f'<li><a href="{base}{u}">{esc(t)}</a></li>' for t, u in NAV]
    items.append(f'<li class="m-only"><a href="{base}contact/">Contact</a></li>')
    items.append(f'<li class="m-only"><a class="btn btn-p m-cta" href="{cta_href}" data-cta="mobile-menu">Arrange a Light Study</a></li>')
    other = cfg['other']
    ocfg = COUNTRY[other]
    loc = (f'<details class="dd loc"><summary class="chev"><span class="vh">Country and language: </span><span class="lg">{cfg["name"]}</span><span class="cc">{cc.upper()}</span>'
           '<span aria-hidden="true">·</span><span>EN</span></summary><div class="loc-p"><p class="mg-h">Country and language</p><ul>'
           f'<li><span class="now">{cfg["name"]}</span><span>English</span></li>'
           + ('<li><span>Canada</span><span class="soon" lang="fr">Français, bientôt</span></li>' if cc == 'ca' else '')
           + f'<li><span>{ocfg["name"]}</span><a href="{partner_url(ctx, other)}" hreflang="{ocfg["lang"]}" data-country="{other}">English</a></li>'
           '<li><span>United States</span><span class="soon">Coming soon</span></li><li><span>United Kingdom</span><span class="soon">Coming soon</span></li>'
           '<li><a href="/" hreflang="x-default">Change country</a></li></ul></div></details>')
    return (f'<header class="hd" id="top"><div class="wrap hd-in"><a class="brand" href="{base}" aria-label="LifeSpace Blinds, {cfg["name"]} home">{logo()}</a>'
            f'<nav class="nav" id="menu" aria-label="Main"><ul class="nav-l">{"".join(items)}</ul></nav>'
            f'<div class="hd-r">{loc}<a class="btn btn-p hd-cta" href="{cta_href}" data-cta="header">Arrange a Light Study</a>'
            '<a class="mtog" href="#menu" aria-controls="menu" aria-label="Open menu"><span class="burger" aria-hidden="true"></span><span>Menu</span></a></div></div></header>')


def footer(ctx):
    cc = ctx.cc
    year = str(datetime.date.today().year)
    legal = ('<ul><li><a href="/privacy/">Privacy notice</a></li><li><a href="/terms/">Terms of use</a></li><li><a href="/accessibility/">Website accessibility</a></li>'
             '<li><button class="linkbtn" type="button" data-cookie-open>Cookie settings</button></li><li><a href="/" hreflang="x-default">Change country</a></li></ul>')
    if cc == 'global':
        def col(t, items):
            return f'<div><h2>{esc(t)}</h2><ul>' + ''.join(f'<li><a href="{u}">{esc(x)}</a></li>' for x, u in items) + '</ul></div>'
        cols = (col('Canada', [('LifeSpace Canada', '/ca-en/'), ('Light Study', '/ca-en/light-study/'), ('Areas we serve', '/ca-en/areas-we-serve/'), ('Advice', '/ca-en/blog/')])
                + col('India', [('LifeSpace India', '/in-en/'), ('Light Study', '/in-en/light-study/'), ('Areas we serve', '/in-en/areas-we-serve/'), ('Advice', '/in-en/blog/')])
                + col('Company', [('About', '/about/'), ('Privacy notice', '/privacy/'), ('Terms of use', '/terms/'), ('Website accessibility', '/accessibility/')]))
        name = 'LifeSpace Blinds'
        cta = '<a class="btn" href="/#choose" data-cta="footer">Choose your country</a>'
        home = '/'
    else:
        cfg = COUNTRY[cc]
        base = cfg['base']
        prod = [(t, f'{base}{s}/') for g, items in cfg['menu'][:2] for t, s in items] + [(cfg['all_products'], base + 'blinds/')]
        comp = [(t, base + u) for t, u in FOOT_COMPANY] + [(cfg['trade_label'], base + 'trade/')]
        helpl = [(t, base + u) for t, u in FOOT_HELP]
        areas = [(n, f'{base}{c}/') for c, n in cfg['regions']] + [(cfg['areas_all'], base + 'areas-we-serve/')]

        def col(t, items):
            return f'<div><h2>{esc(t)}</h2><ul>' + ''.join(f'<li><a href="{u}">{esc(x)}</a></li>' for x, u in items) + '</ul></div>'
        cols = col('Products' if cc == 'ca' else 'Blinds', prod) + col('Company', comp) + col('Help', helpl) + col('Where we work', areas)
        bn = ctx.site.get(cfg['business_key'], '')
        name = esc(bn) if bn else ctx.marks.mark('site-data', 'registered business name')
        cta_href = '#arrange' if ctx.has_form else base + 'light-study/'
        cta = f'<a class="btn" href="{cta_href}" data-cta="footer">Arrange a Light Study</a>'
        home = base
    return (f'<footer class="ft"><div class="wrap"><div class="ft-t ft{cc}"><div class="ft-b"><a href="{home}" aria-label="LifeSpace Blinds home">{logo()}</a>'
            '<p class="ft-line">Every hour, exactly right.</p><p>We reply to every message within one working day.</p>' + cta + '</div>' + cols + '</div>'
            f'<div class="ft-x"><p>© {year} {name}. All rights reserved.</p>{legal}</div></div></footer>')


COOKIE = '''<section class="ck" id="ck" aria-labelledby="ck-h" data-nosnippet hidden>
<h2 id="ck-h">Cookies on this site</h2>
<p>We use cookies that are needed for the site to work. With your permission, we’d also like to use cookies that help us understand how the site is used, so we can improve it. <a href="/privacy/">Privacy notice</a></p>
<div class="ck-b"><button class="btn btn-p" type="button" data-ck="all">Accept all</button><button class="btn btn-o" type="button" data-ck="necessary">Necessary only</button><button class="btn btn-o" type="button" data-ck="choose">Choose</button></div>
</section>
<dialog class="cks" id="cks" aria-labelledby="cks-h" data-nosnippet>
<form method="dialog">
<h2 id="cks-h">Cookie settings</h2>
<div class="row"><div><strong>Necessary</strong><p>Needed for the site to work, such as remembering your country and your cookie choices. Always on.</p></div><span class="on">Always on</span></div>
<div class="row"><div><strong id="ca-t">Analytics</strong><p id="ca-d">Help us understand which pages are useful. Information is grouped and not used to identify you.</p></div><input type="checkbox" id="ck-an" aria-labelledby="ca-t" aria-describedby="ca-d"></div>
<div class="bt"><button class="btn btn-p" type="submit" value="save">Save choices</button><button class="btn btn-o" type="submit" value="cancel">Close</button></div>
</form>
</dialog>'''


def mbar(ctx):
    if ctx.cc == 'global' or ctx.page.type in ('global-legal',):
        return ''
    href = '#arrange' if ctx.has_form else COUNTRY[ctx.cc]['base'] + 'light-study/'
    return f'<div class="mbar" id="mbar"><a class="btn btn-p" href="{href}" data-cta="mobile-bar">Arrange a Light Study</a></div>'


# ---------------------------------------------------------------- structured data
def ld_graph(ctx):
    pg = ctx.page
    url = D + pg.url
    sl = [s.split(' (')[0].strip() for s in pg.fm.get('schema', [])]
    area_txt = None
    for s in pg.fm.get('schema', []):
        m = re.match(r'Service \(areaServed (.+)\)', s)
        if m:
            area_txt = m.group(1)
    g = []
    org_id = D + '/#organization'

    def area(n):
        wiki = {'Nova Scotia': 'Nova_Scotia', 'New Brunswick': 'New_Brunswick', 'Prince Edward Island': 'Prince_Edward_Island',
                'Newfoundland and Labrador': 'Newfoundland_and_Labrador', 'Kerala': 'Kerala', 'Tamil Nadu': 'Tamil_Nadu', 'Karnataka': 'Karnataka'}
        return {'@type': 'AdministrativeArea', 'name': n, 'sameAs': 'https://en.wikipedia.org/wiki/' + wiki[n]}
    if 'Organization' in sl:
        org = {'@type': 'Organization', '@id': org_id, 'name': 'LifeSpace Blinds', 'alternateName': 'LifeSpace', 'url': D + '/',
               'logo': {'@type': 'ImageObject', '@id': D + '/#logo', 'url': D + '/assets/brand/lifespace-logo-512.png', 'width': 512, 'height': 512},
               'image': {'@id': D + '/#logo'}, 'slogan': 'Every hour, exactly right.',
               'description': ('LifeSpace Blinds is a family-run window covering company headquartered in Halifax, Nova Scotia, with teams in Atlantic Canada and South India. '
                               'It plans, measures and fits made-to-measure blinds, shades, shutters and motorized shading for homes and commercial projects, '
                               'starting every project with a Light Study in the client’s home.'),
               'address': {'@type': 'PostalAddress', 'addressLocality': 'Halifax', 'addressRegion': 'NS', 'addressCountry': 'CA'},
               'areaServed': [area(n) for _, n in COUNTRY['ca']['regions']] + [area(n) for _, n in COUNTRY['in']['regions']]}
        if ctx.site.get('founding_year'):
            org['foundingDate'] = ctx.site['founding_year']
        cps = []
        if ctx.site.get('PHONE_CA'):
            cps.append({'@type': 'ContactPoint', 'contactType': 'customer service', 'telephone': ctx.site['PHONE_CA'], 'areaServed': 'CA', 'availableLanguage': ['English', 'French']})
        if ctx.site.get('PHONE_IN'):
            cps.append({'@type': 'ContactPoint', 'contactType': 'customer service', 'telephone': ctx.site['PHONE_IN'], 'areaServed': 'IN', 'availableLanguage': ['English']})
        if cps:
            org['contactPoint'] = cps
        g.append(org)
    if 'WebSite' in sl:
        g.append({'@type': 'WebSite', '@id': D + '/#website', 'url': D + '/', 'name': 'LifeSpace Blinds', 'alternateName': 'LifeSpace',
                  'publisher': {'@id': org_id}, 'inLanguage': ['en-CA', 'en-IN']})
    ptype = next((t for t in ('ContactPage', 'AboutPage', 'CollectionPage', 'WebPage') if t in sl), 'WebPage')
    node = {'@type': ptype, '@id': url + '#webpage', 'url': url, 'name': smart(pg.title), 'description': smart(pg.meta),
            'inLanguage': pg.locale if pg.locale != 'x-default' else 'en', 'isPartOf': {'@id': D + '/#website'}}
    if crumbs_list(ctx):
        node['breadcrumb'] = {'@id': url + '#breadcrumb'}
    if pg.updated:
        node['dateModified'] = pg.updated
    if pg.type in ('country-home', 'global-home'):
        node['about'] = {'@id': org_id}
        node['speakable'] = {'@type': 'SpeakableSpecification', 'cssSelector': ['#h1', '#lede']}
    if pg.type == 'blog':
        rv = pg.fm.get('reviewed_by', '')
        if rv and '{{' not in rv:
            node['reviewedBy'] = {'@type': 'Person', 'name': rv, 'worksFor': {'@id': org_id}}
            node['lastReviewed'] = pg.updated
    g.append(node)
    cl = crumbs_list(ctx)
    if cl:
        g.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb',
                  'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': smart(lb), 'item': D + u} for i, (lb, u) in enumerate(cl, 1)]})
    if 'Service' in sl:
        svc = {'@type': 'Service', '@id': url + '#service', 'name': smart(pg.h1), 'serviceType': pg.fm.get('primary_keyword', ''), 'url': url,
               'provider': {'@id': org_id}}
        if area_txt:
            hub = pg.type in ('location-province', 'location-state', 'location-region')
            svc['areaServed'] = {'@type': 'AdministrativeArea' if hub else 'City', 'name': area_txt}
        elif pg.country in COUNTRY:
            svc['areaServed'] = [area(n) for _, n in COUNTRY[pg.country]['regions']]
        g.append(svc)
    if 'BlogPosting' in sl:
        au = pg.fm.get('author', '')
        bp = {'@type': 'BlogPosting', '@id': url + '#article', 'headline': smart(pg.h1), 'description': smart(pg.meta),
              'datePublished': str(pg.fm.get('published', '')), 'dateModified': pg.updated, 'publisher': {'@id': org_id},
              'mainEntityOfPage': {'@id': url + '#webpage'}, 'articleSection': pg.fm['category'].split('|')[0], 'inLanguage': pg.locale,
              'author': ({'@type': 'Person', 'name': au, 'worksFor': {'@id': org_id}} if au and '{{' not in au else {'@id': org_id})}
        g.append(bp)
    if 'Blog' in sl:
        g.append({'@type': 'Blog', '@id': url + '#blog', 'name': smart(pg.h1), 'publisher': {'@id': org_id}, 'url': url,
                  'blogPost': [{'@id': D + u + '#article'} for u in ctx.listed]})
    if pg.type == 'blog-category' and ctx.listed:
        g.append({'@type': 'ItemList', '@id': url + '#articles', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'url': D + u} for i, u in enumerate(ctx.listed, 1)]})
    if ctx.faq:
        g.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in ctx.faq]})
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


# ---------------------------------------------------------------- head
HEAD_JS = ("window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
           "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500});"
           "gtag('set','ads_data_redaction',true);"
           "try{var c=JSON.parse(localStorage.getItem('ls-consent')||'null');if(c&&c.v===1&&c.a===true){gtag('consent','update',{analytics_storage:'granted'});}}catch(e){}"
           "dataLayer.push({'gtm.blocklist':['customScripts']});")
GTM_LOADER = ("(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','" + GTM + "');")
HEAD_JS_PREVIEW = HEAD_JS          # review copies never load Tag Manager or send analytics
HEAD_JS = HEAD_JS + GTM_LOADER

SPEC_RULES = json.dumps({'prerender': [{'where': {'and': [{'href_matches': '/*'}, {'not': {'href_matches': '/api/*'}}, {'not': {'selector_matches': '[rel~=nofollow]'}}]}, 'eagerness': 'moderate'}]}, separators=(',', ':'))

OG = {'ca': ('/assets/og/ca-en.png', 'A Halifax clapboard window at four o’clock, its shade half lowered, with the LifeSpace Blinds logo'),
      'in': ('/assets/og/in-en.png', 'A white Kerala-style house at four o’clock, a zebra blind on the west window, with the LifeSpace Blinds logo'),
      'global': ('/assets/og/default.png', 'The four LifeSpace hours, Dawn, Daylight, Four O’Clock and Midnight, with the LifeSpace Blinds logo')}


def head(ctx):
    pg = ctx.page
    url = D + pg.url
    noindex = ctx.target == 'staging' or not pg.index
    robots = 'noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'
    lang = 'en' if pg.locale == 'x-default' else pg.locale
    hl = ''.join(f'<link rel="alternate" hreflang="{k}" href="{D}{v}">' for k, v in (pg.fm.get('hreflang') or {}).items())
    og_img, og_alt = OG[ctx.cc]
    og_locale = COUNTRY[ctx.cc]['og_locale'] if ctx.cc in COUNTRY else 'en_CA'
    alt_loc = ''
    if pg.fm.get('hreflang'):
        for k in pg.fm['hreflang']:
            if k.startswith('en-') and k.replace('-', '_') != og_locale:
                alt_loc += f'<meta property="og:locale:alternate" content="{k.replace("-", "_")}">'
    geo = ''
    if pg.type in ('country-home', 'global-home') and (ctx.cc == 'ca' or ctx.cc == 'global'):
        r, n, pos = COUNTRY['ca']['geo']
        geo = (f'<meta name="geo.region" content="{r}"><meta name="geo.placename" content="{n}"><meta name="geo.position" content="{pos}">'
               f'<meta name="ICBM" content="{pos.replace(";", ", ")}">')
    elif pg.place and pg.region:
        r = COUNTRY[ctx.cc]['region_code'][pg.region]
        rn = dict(COUNTRY[ctx.cc]['regions'])[pg.region]
        pn = pg.place if pg.place == rn or rn in pg.place else f'{pg.place}, {rn}'
        geo = f'<meta name="geo.region" content="{r}"><meta name="geo.placename" content="{esc(pn)}">'
    a = ctx.assets
    pre = ''.join(f'<link rel="preload" href="{a["font"](f)}" as="font" type="font/woff2" crossorigin>'
                  for f in ('newsreader-latin-400-normal.woff2', 'urbanist-latin-400-normal.woff2'))
    if pg.type == 'country-home':
        pre += f'<link rel="preload" href="{a["font"]("urbanist-latin-700-normal.woff2")}" as="font" type="font/woff2" crossorigin>'
    search = ''
    if ctx.target == 'preview' and pg.url == '/':
        search = ('<meta name="claude:search" content="Review copy of the LifeSpace Blinds website for Canada and India: a country chooser, two country home pages with an '
                  'illustrated window that changes with the hour, product, location, advice and help pages, forms and questions. Calm editorial look in slate blue, '
                  'pale grey and warm amber, like a premium brand site.">\n')
    ogt = smart(pg.title)
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="ltr" data-env="{'live' if ctx.target == 'production' else ctx.target}" data-country="{ctx.cc}" data-areas="{(COUNTRY[ctx.cc]['base'] + 'areas.json') if ctx.cc in COUNTRY else ''}" data-type="{pg.type}"{(' data-turnstile="' + esc(ctx.site['TURNSTILE_SITEKEY']) + '"') if ctx.site.get('TURNSTILE_SITEKEY') and ctx.target != 'preview' else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(smart(pg.title))}</title>
{search}<meta name="description" content="{esc(smart(pg.meta))}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
{hl}
<script>{HEAD_JS_PREVIEW if ctx.target == 'preview' else HEAD_JS}</script>
{'' if ctx.target == 'preview' else '<link rel="preconnect" href="https://www.googletagmanager.com">'}
{pre}
<link rel="stylesheet" href="{a['css']}">
<meta name="theme-color" content="#ECF0F1">
<meta name="color-scheme" content="light">
<meta name="format-detection" content="telephone=no">
<meta name="referrer" content="strict-origin-when-cross-origin">
{geo}
<meta property="og:type" content="{'article' if pg.type == 'blog' else 'website'}">
<meta property="og:site_name" content="LifeSpace Blinds">
<meta property="og:title" content="{esc(ogt)}">
<meta property="og:description" content="{esc(smart(pg.meta))}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{og_locale}">{alt_loc}
<meta property="og:image" content="{D}{og_img}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(ogt)}">
<meta name="twitter:description" content="{esc(smart(pg.meta))}">
<meta name="twitter:image" content="{D}{og_img}">
<meta name="twitter:image:alt" content="{esc(og_alt)}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="text/plain" title="LLMs.txt" href="/llms.txt">
<link rel="alternate" type="text/plain" title="LLMs-full.txt" href="/llms-full.txt">
<link rel="sitemap" type="application/xml" title="Sitemap" href="/sitemap.xml">
<script type="application/ld+json">{ld_graph(ctx)}</script>
{'' if ctx.target == 'preview' else '<script type="speculationrules">' + SPEC_RULES + '</script>'}
</head>
'''


def render(ctx, all_pages):
    ctx.all_pages = all_pages
    pg = ctx.page
    if pg.type == 'country-home':
        main = tpl_country_home(ctx)
    elif pg.type == 'global-home':
        main = tpl_global_home(ctx)
    elif pg.type == 'blog':
        main = tpl_post(ctx)
    else:
        main = tpl_generic(ctx)
    body = (f'<body class="t-{pg.type} c-{ctx.cc}">\n'
            + ('' if ctx.target == 'preview' else f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" hidden title="Google Tag Manager"></iframe></noscript>\n')
            + f'<svg width="0" height="0" hidden aria-hidden="true" focusable="false">{LOGO_SYMBOL}</svg>\n'
            '<a class="skip" href="#main">Skip to main content</a>\n'
            + header(ctx) + '\n<main id="main">\n' + main + '\n</main>\n' + footer(ctx) + '\n' + COOKIE + mbar(ctx)
            + f'\n<script src="{ctx.assets["js"]}" defer></script>\n</body>\n</html>\n')
    return head(ctx) + body
