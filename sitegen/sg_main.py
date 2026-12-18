#!/usr/bin/env python3
"""Build the LifeSpace Blinds website.

    python3 sitegen/sg_main.py --target production   # what Cloudflare Pages runs; stops while any owner placeholder is left
    python3 sitegen/sg_main.py --target staging      # same files, every page noindex, placeholders shown as marks
    python3 sitegen/sg_main.py --target preview      # review copy for claude.ai (relative links, forms simulate)
"""
import argparse
import base64
import collections
import datetime
import hashlib
import secrets
import unicodedata
from html.parser import HTMLParser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sg_build as B
from sg_data import BUILD, COUNTRY, D, ROOT, Page, area_index, load_pages, load_site_data
from sg_scenes import hour_css
from sg_text import esc

OUT = {'production': f'{ROOT}/public', 'staging': f'{ROOT}/public-staging', 'preview': f'{ROOT}/public-preview'}
LOGOS = f'{ROOT}/brand/logos'
RASTER = f'{ROOT}/brand/raster'


def sha(s):
    return "'sha256-" + base64.b64encode(hashlib.sha256(s.encode('utf-8')).digest()).decode() + "'"


def font_url(target, file):
    if target == 'preview':
        fam = file.split('-latin')[0]
        ver = {'newsreader': 'newsreader@5.0.18', 'urbanist': 'urbanist@5.0.18', 'ibm-plex-mono': 'ibm-plex-mono@5.3.2'}[fam]
        return f'https://cdn.jsdelivr.net/npm/@fontsource/{ver}/files/{file}'
    return '/assets/fonts/' + file


def fallback(name, local, ua, a, dsc, wavg, fua, fwavg):
    sa = (wavg / ua) / (fwavg / fua)
    return (f'@font-face{{font-family:"{name}";src:local("{local}");size-adjust:{sa*100:.2f}%;'
            f'ascent-override:{a/(ua*sa)*100:.2f}%;descent-override:{dsc/(ua*sa)*100:.2f}%;line-gap-override:0%}}')


def build_css(target):
    fonts = [f'@font-face{{font-family:"{f}";src:url({font_url(target, file)}) format("woff2");font-weight:{w};font-style:{st};font-display:swap;unicode-range:{B.LATIN}}}'
             for f, file, w, st, _ in B.FONTS]
    fonts.append(fallback('Newsreader Fallback', 'Georgia', 2000, 1470, 530, 857, 2048, 913))
    fonts.append(fallback('Urbanist Fallback', 'Arial', 2000, 1900, 500, 883, 2048, 913))
    base = open(os.path.join(HERE, 'site_base.css'), encoding='utf-8').read()
    extra = open(os.path.join(HERE, 'site_extra.css'), encoding='utf-8').read()
    css = base.replace('[[FONTS]]', '\n'.join(fonts)).replace('[[HOURCSS]]', hour_css()) + extra
    css = re.sub(r'\n\s*\n', '\n', css)
    return css


def write(path, data, mode='w'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if mode == 'wb':
        open(path, 'wb').write(data)
    else:
        open(path, 'w', encoding='utf-8').write(data)


# ---------------------------------------------------------------- utility pages (ui-copy.md section 7)
def utility_pages(site, target, assets, pages):
    out = {}
    specs = [
        ('/404.html', 'global', 'This page isn’t here', 'The page may have moved, or the address may be mistyped. Here are some good places to start.', '404'),
        ('/unsubscribe/', 'global', 'You’re unsubscribed', 'We won’t send you any more ideas and news. You’ll still hear from us about any project or warranty you have with us.', 'unsub'),
    ]
    for cc in ('ca', 'in'):
        base = COUNTRY[cc]['base']
        specs.append((base + 'thank-you/', cc, 'Thank you.', 'We’ve received your request and will be in touch within one working day to arrange a time that suits you.', 'thanks'))
        specs.append((base + 'service-request-received/', cc, 'Thank you.',
                      'We’ve received your request and will reply within one working day. If it’s covered by your five-year limited warranty, we’ll tell you what happens next.', 'service'))
    for url, cc, h1, body, kind in specs:
        cname = {'ca': ' Canada', 'in': ' India'}.get(cc, '')
        ttl = {'thanks': 'Request received', 'service': 'Service request received'}.get(kind, h1.rstrip('.'))
        fm = {'url': url, 'type': 'utility', 'locale': COUNTRY[cc]['lang'] if cc in COUNTRY else 'x-default', 'title': f'{ttl} | LifeSpace Blinds{cname}',
              'h1': h1, 'meta_description': body, 'schema': ['WebPage'], 'index': False}
        pg = Page(url, fm, f'# {h1}\n')
        pg.country = cc
        ctx = B.Ctx(pg, site, target, [p for p in pages if p.type == 'blog'], {p.url: p for p in pages}, assets)
        ctx.all_pages = pages
        if kind == '404':
            links = [('Arrange a Light Study', '/ca-en/light-study/'), ('Blinds and shades in Canada', '/ca-en/blinds/'), ('Blinds in India', '/in-en/blinds/'),
                     ('Areas we serve in Canada', '/ca-en/areas-we-serve/'), ('Areas we serve in India', '/in-en/areas-we-serve/'), ('Advice', '/ca-en/blog/'), ('Contact', '/ca-en/contact/')]
            extra = '<p class="small">Looking for Canada or India? <a href="/">Choose your country</a>.</p>'
        elif kind in ('thanks', 'service'):
            base = COUNTRY[cc]['base']
            links = [('How it works', base + 'how-it-works/'), ('Advice', base + 'blog/'), ('Back to the home page', base)]
            extra = '<p>We’ll contact you within one working day. Meanwhile, you might like to read how a Light Study works.</p>'
        else:
            links = [('LifeSpace Canada', '/ca-en/'), ('LifeSpace India', '/in-en/')]
            extra = ''
        lis = ''.join(f'<li><a href="{u}">{esc(t)}</a></li>' for t, u in links)
        main = (f'<section class="util"><div class="wrap"><p class="stamp">LifeSpace Blinds</p><h1 id="h1">{esc(h1)}</h1><p class="lede">{esc(body)}</p>{extra}'
                f'<ul class="lk">{lis}</ul></div></section>')
        html = (B.head(ctx) + f'<body class="t-utility c-{cc}">\n<a class="skip" href="#main">Skip to main content</a>\n'
                f'<svg width="0" height="0" hidden aria-hidden="true" focusable="false">{B.LOGO_SYMBOL}</svg>\n'
                + B.header(ctx) + f'\n<main id="main">{main}</main>\n' + B.footer(ctx) + '\n' + B.COOKIE + f'\n<script src="{assets["js"]}" defer></script>\n</body>\n</html>\n')
        out[url] = html
    return out


# ---------------------------------------------------------------- site files
AI_AND_SEARCH = [
    # search engines
    'Googlebot', 'Googlebot-Image', 'Googlebot-News', 'Googlebot-Video', 'Storebot-Google', 'Google-InspectionTool', 'GoogleOther', 'GoogleOther-Image',
    'GoogleOther-Video', 'AdsBot-Google', 'AdsBot-Google-Mobile', 'Mediapartners-Google', 'Bingbot', 'BingPreview', 'MSNBot', 'MSNBot-Media', 'AdIdxBot',
    'DuckDuckBot', 'DuckAssistBot', 'YandexBot', 'YandexImages', 'YandexAdditional', 'YandexAdditionalBot', 'Baiduspider', 'Baiduspider-image', 'Slurp',
    'Applebot', 'Yeti', 'SeznamBot', 'Qwantbot', 'PetalBot', 'Sogou web spider', '360Spider', 'MojeekBot', 'Naverbot',
    # AI search, answer and training crawlers
    'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'Claude-Web', 'anthropic-ai', 'Google-Extended',
    'Google-CloudVertexBot', 'PerplexityBot', 'Perplexity-User', 'Applebot-Extended', 'Meta-ExternalAgent', 'Meta-ExternalFetcher', 'FacebookBot',
    'Amazonbot', 'Bytespider', 'CCBot', 'MistralAI-User', 'cohere-ai', 'cohere-training-data-crawler', 'Diffbot', 'YouBot', 'PhindBot', 'Timpibot',
    'AI2Bot', 'Ai2Bot-Dolma', 'omgili', 'omgilibot', 'Webzio-Extended', 'ImagesiftBot', 'Kangaroo Bot', 'PanguBot', 'iaskspider', 'Brightbot',
    'LinerBot', 'Andibot', 'Bravebot', 'ExaBot',
    # link previews
    'facebookexternalhit', 'Twitterbot', 'LinkedInBot', 'Pinterestbot', 'Slackbot', 'Slackbot-LinkExpanding', 'WhatsApp', 'TelegramBot', 'Discordbot',
]
ARCHIVES = ['ia_archiver', 'IA_Archiver', 'ia_archiver-web.archive.org', 'ia_archiver/1.6', 'archive.org_bot', 'Archive.org_bot', 'ARCHIVE.ORG_BOT',
            'archive.org_bot/3.3.0', 'archive.org_bot/3.3.1', 'archive.org', 'Archive.org', 'special_archiver', 'Special_Archiver', 'special_archiver/3.1.1',
            'Wayback Machine', 'wayback', 'Wayback', 'WaybackMachine', 'wayback-machine', 'Wayback Machine Live Record', 'Save Page Now',
            'Heritrix', 'heritrix', 'HERITRIX', 'heritrix/3.4.0', 'heritrix/3.3.0', 'heritrix/1.14.4', 'ArchiveBot', 'archivebot', 'ArchiveTeam',
            'archiveteam', 'ArchiveTeam ArchiveBot', 'archive.today', 'archive.is', 'archive.ph']


def robots_txt():
    allow = '\n'.join(f'User-agent: {u}' for u in AI_AND_SEARCH)
    block = '\n'.join(f'User-agent: {u}' for u in ARCHIVES)
    return f'''# robots.txt for lifespaceblinds.com
# Every major search engine, AI search and answer engine, and link preview service is welcome to read the whole site.
# Internet Archive and Wayback Machine crawlers, and other web archivers, are not.
# Pages kept out of search carry a noindex tag instead of a block here, so crawlers can still see it.
# Names are matched without regard to case (RFC 9309); case and version variants are listed anyway.

{allow}
Allow: /
Disallow: /api/

{block}
Disallow: /

User-agent: *
Allow: /
Disallow: /api/

Sitemap: {D}/sitemap.xml
'''


def sitemaps(pages):
    groups = collections.OrderedDict([('global', []), ('ca-en', []), ('in-en', [])])
    for p in pages:
        if not p.index:
            continue
        key = 'ca-en' if p.country == 'ca' else 'in-en' if p.country == 'in' else 'global'
        groups[key].append(p)
    files = {}
    today = datetime.date.today().isoformat()
    idx = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for key, ps in groups.items():
        rows = ['<?xml version="1.0" encoding="UTF-8"?>',
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        last = max((str(p.updated) for p in ps), default=today)
        for p in ps:
            alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{D}{v}"/>' for k, v in (p.fm.get('hreflang') or {}).items())
            rows.append(f'<url><loc>{D}{p.url}</loc><lastmod>{p.updated}</lastmod>{alt}</url>')
        rows.append('</urlset>')
        name = f'sitemap-{key}.xml'
        files[name] = '\n'.join(rows) + '\n'
        idx.append(f'<sitemap><loc>{D}/{name}</loc><lastmod>{last}</lastmod></sitemap>')
    idx.append('</sitemapindex>')
    files['sitemap.xml'] = '\n'.join(idx) + '\n'
    return files


def security_headers(script_hashes):
    """Security headers for every HTML response. Written to _headers for static files and to functions-lib/headers.js
    for the responses the Pages Functions build, so both always carry identical values."""
    csp = ("default-src 'self'; script-src 'self' " + ' '.join(script_hashes) + " https://www.googletagmanager.com https://challenges.cloudflare.com; "
           "style-src 'self'; img-src 'self' data: https://www.googletagmanager.com https://*.google-analytics.com https://*.googletagmanager.com; "
           "font-src 'self'; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com https://challenges.cloudflare.com; "
           "frame-src https://challenges.cloudflare.com https://www.googletagmanager.com; form-action 'self'; base-uri 'none'; object-src 'none'; "
           "frame-ancestors 'none'; manifest-src 'self'; worker-src 'none'; upgrade-insecure-requests")
    perms = ('accelerometer=(), autoplay=(), browsing-topics=(), camera=(), display-capture=(), encrypted-media=(), fullscreen=(self), geolocation=(), '
             'gyroscope=(), hid=(), magnetometer=(), microphone=(), midi=(), payment=(), picture-in-picture=(), publickey-credentials-get=(), '
             'screen-wake-lock=(), serial=(), sync-xhr=(), usb=(), xr-spatial-tracking=()')
    return {'Strict-Transport-Security': 'max-age=63072000; includeSubDomains; preload', 'Content-Security-Policy': csp,
            'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Permissions-Policy': perms, 'Cross-Origin-Opener-Policy': 'same-origin', 'X-Permitted-Cross-Domain-Policies': 'none'}


def headers_file(script_hashes):
    lines = '\n'.join(f'  {k}: {v}' for k, v in security_headers(script_hashes).items())
    return f'''# Security and caching headers for Cloudflare Pages. Applied to every static response from the site.
# Generated by sitegen/sg_main.py. The Pages Functions send the same values (functions-lib/headers.js).
/*
  ! Access-Control-Allow-Origin
{lines}

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/*/areas.json
  Cache-Control: public, max-age=3600
  X-Robots-Tag: noindex

/sitemap*.xml
  Cache-Control: public, max-age=3600

/.well-known/security.txt
  Cache-Control: public, max-age=86400
'''


# ---------------------------------------------------------------- Pages Functions support files
REGION_CODE = {'ns': 'NS', 'nb': 'NB', 'pei': 'PE', 'nl': 'NL', 'kl': 'KL', 'tn': 'TN', 'ka': 'KA'}
STATE_SUFFIX = re.compile(r',\s*(Nova Scotia|New Brunswick|Prince Edward Island|Newfoundland and Labrador|Newfoundland|Labrador|NS|NB|PEI|PE|NL|'
                          r'Kerala|Tamil Nadu|Karnataka)\s*$')
# Older or alternative spellings that the visitor-location data may still use, mapped to the name of our page.
PLACE_ALIASES = {'Cochin': 'Kochi', 'Ernakulam': 'Kochi', 'Trivandrum': 'Thiruvananthapuram', 'Calicut': 'Kozhikode', 'Trichur': 'Thrissur',
                 'Alleppey': 'Alappuzha', 'Quilon': 'Kollam', 'Palghat': 'Palakkad', 'Cannanore': 'Kannur', 'Tellicherry': 'Thalassery',
                 'Madras': 'Chennai', 'Trichy': 'Tiruchirappalli', 'Tiruchi': 'Tiruchirappalli', 'Tuticorin': 'Thoothukudi', 'Tanjore': 'Thanjavur',
                 'Ooty': 'Udhagamandalam', 'Conjeevaram': 'Kanchipuram', 'Bangalore': 'Bengaluru', 'Mysore': 'Mysuru', 'Mangalore': 'Mangaluru',
                 'Hubli': 'Hubballi', 'Belgaum': 'Belagavi', 'Gulbarga': 'Kalaburagi', 'Bijapur': 'Vijayapura', 'Shimoga': 'Shivamogga',
                 'Bellary': 'Ballari', 'Tumkur': 'Tumakuru', 'Hospet': 'Hosapete', 'Chikmagalur': 'Chikkamagaluru', 'Pondicherry': 'Puducherry'}


def norm_place(name):
    """Match key for a place name. functions-lib/geo-match.js applies exactly the same steps to the visitor's city."""
    t = unicodedata.normalize('NFD', name)
    t = ''.join(ch for ch in t if unicodedata.category(ch) != 'Mn').lower()
    t = re.sub(r"[\u2019'.]", '', t)
    t = re.sub(r'[-\u2013,/()]', ' ', t)
    t = re.sub(r'\bsaint\b', 'st', t)
    t = re.sub(r'\bsainte\b', 'ste', t)
    return re.sub(r'\s+', ' ', t).strip()


def geo_map(rows_by_cc):
    """City lookup for the edge: region code, then match key, to [page URL, display name]. Ambiguous names are left out."""
    out = {}
    for cc, rows in rows_by_cc.items():
        cand = collections.defaultdict(lambda: collections.defaultdict(set))   # (region, key) -> level -> {(url, display)}
        by_name = {}
        for r in rows:
            reg = REGION_CODE.get(r['p'])
            if not reg:
                continue
            base = STATE_SUFFIX.sub('', r['n']).strip()
            disp = base.split(',')[0].strip()
            entry = (r['u'], disp)
            cand[(reg, norm_place(base))][0].add(entry)
            if ',' in base:
                cand[(reg, norm_place(disp))][1].add(entry)
            by_name[norm_place(disp)] = (reg, entry)
            for c in r.get('c') or []:
                cand[(reg, norm_place(c))][3].add(entry)
            for c in r.get('s') or []:
                cand[(reg, norm_place(c))][4].add(entry)
        for alias, target in PLACE_ALIASES.items():
            hit = by_name.get(norm_place(target))
            if hit:
                cand[(hit[0], norm_place(alias))][2].add(hit[1])
        regions = {}
        for (reg, key), levels in sorted(cand.items()):
            best = levels[min(levels)]
            if key and len({u for u, _ in best}) == 1:
                regions.setdefault(reg, {})[key] = list(sorted(best)[0])
        out[cc] = regions
    return out


def functions_lib(script_hashes, rows_by_cc, htmls):
    lib = f'{ROOT}/functions-lib'
    os.makedirs(lib, exist_ok=True)
    note = '// Generated by sitegen/sg_main.py on every build. Do not edit by hand.\n'
    write(f'{lib}/headers.js', note + 'export const SECURITY_HEADERS = Object.freeze(' + json.dumps(security_headers(script_hashes), indent=2) + ');\n')
    from sg_comp import MARKETING
    wording = re.sub(r'<[^>]+>', '', MARKETING).strip()
    write(f'{lib}/forms.js', note + '// Every form that posts to /api/, read from the built pages: field type, required, maximum length and allowed options.\n'
          + 'export const FORMS = ' + json.dumps(form_rules(htmls), ensure_ascii=False, indent=1) + ';\n'
          + '// The marketing consent wording shown next to the tick box, stored with every request that ticks it.\n'
          + 'export const MARKETING_WORDING = ' + json.dumps(wording, ensure_ascii=True) + ';\n')
    g = geo_map(rows_by_cc)
    pages, index, places = {}, {}, {}
    for cc, regions in g.items():
        lst, pos = [], {}
        for reg, keys in regions.items():
            for key, entry in keys.items():
                t = tuple(entry)
                if t not in pos:
                    pos[t] = len(lst)
                    lst.append(list(t))
                index.setdefault(cc, {}).setdefault(reg, {})[key] = pos[t]
        pages[cc] = lst
    write(f'{lib}/geo.js', note + '// PAGES: [page URL, place name]. GEO: country, region code, match key, index into PAGES.\n'
          + 'export const PAGES = ' + json.dumps(pages, ensure_ascii=False, separators=(',', ':')) + ';\n'
          + 'export const GEO = ' + json.dumps(index, ensure_ascii=False, separators=(',', ':')) + ';\n')


class _FormScan(HTMLParser):
    """Reads every form posting to /api/ out of the built pages, so the server-side checks always match the real forms."""

    def __init__(self, forms):
        super().__init__(convert_charrefs=True)
        self.forms, self.cur, self.depth, self.req_at, self.sel, self.opt = forms, None, 0, None, None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'form':
            act = a.get('action') or ''
            self.cur = self.forms.setdefault(act, {}) if act.startswith('/api/') else None
            self.depth, self.req_at = 0, None
            return
        if self.cur is None:
            return
        if tag == 'div':
            self.depth += 1
            if 'data-required-group' in a and self.req_at is None:
                self.req_at = self.depth
        elif tag in ('input', 'textarea', 'select') and a.get('name'):
            kind = a.get('type') or tag
            f = self.cur.setdefault(a['name'], {'type': kind, 'required': False, 'max': 0, 'options': []})
            if 'required' in a or self.req_at is not None:
                f['required'] = True
            if a.get('maxlength'):
                f['max'] = max(f['max'], int(a['maxlength']))
            if kind in ('checkbox', 'radio') and a.get('value') and a['value'] not in f['options']:
                f['options'].append(a['value'])
            if 'multiple' in a:
                f['multiple'] = True
            if tag == 'select':
                self.sel = f
        elif tag == 'option' and self.sel is not None:
            self.opt = [a.get('value'), '']

    def handle_data(self, data):
        if self.opt is not None:
            self.opt[1] += data

    def handle_endtag(self, tag):
        if tag == 'option' and self.opt is not None and self.sel is not None:
            v = self.opt[0] if self.opt[0] is not None else self.opt[1].strip()
            if v and v not in self.sel['options']:
                self.sel['options'].append(v)
            self.opt = None
        elif tag == 'select':
            self.sel = None
        elif tag == 'div' and self.cur is not None:
            if self.req_at is not None and self.depth == self.req_at:
                self.req_at = None
            self.depth -= 1
        elif tag == 'form':
            self.cur = None


def form_rules(htmls):
    forms = {}
    for html in htmls.values():
        if 'action="/api/' in html:
            _FormScan(forms).feed(html)
    return {k: forms[k] for k in sorted(forms)}


ROUTES = {'version': 1, 'description': 'Functions run only for the forms and the two country homes; every other page is served as a static file.',
          'include': ['/api/*', '/ca-en/', '/in-en/'], 'exclude': []}


def indexnow_key():
    """IndexNow key: created once, kept in build/indexnow-key.txt so it never changes between builds."""
    path = f'{BUILD}/indexnow-key.txt'
    if not os.path.exists(path):
        open(path, 'w').write(secrets.token_hex(16) + '\n')
    key = open(path).read().strip()
    if not re.fullmatch(r'[a-f0-9]{32}', key):
        raise SystemExit('build/indexnow-key.txt must hold a 32-character hex key')
    return key


def manifest():
    return json.dumps({'name': 'LifeSpace Blinds', 'short_name': 'LifeSpace', 'start_url': '/', 'display': 'browser', 'background_color': '#ECF0F1',
                       'theme_color': '#2C3E50', 'icons': [{'src': '/assets/brand/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                                                           {'src': '/assets/brand/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                                                           {'src': '/favicon.svg', 'sizes': 'any', 'type': 'image/svg+xml'}]}, indent=2) + '\n'


def clean_svg(path):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<metadata.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<\?xml[^>]*\?>', '', s)
    return s.strip() + '\n'


# ---------------------------------------------------------------- preview: relative links for the claude.ai review copy
def to_relative(html, url):
    here = url if url.endswith('/') else os.path.dirname(url) + '/'
    depth = len([x for x in here.strip('/').split('/') if x])

    def rel(path):
        if not path.startswith('/') or path.startswith('//'):
            return path
        hash_ = ''
        if '#' in path:
            path, h = path.split('#', 1)
            hash_ = '#' + h
        target = path.lstrip('/')
        if path.endswith('/') or path == '':
            target += 'index.html'
        r = '../' * depth + target
        return r + hash_

    html = re.sub(r'(href|src|data-thanks|data-areas|action)="(/[^"]*)"', lambda m: f'{m.group(1)}="{rel(m.group(2)) if m.group(1) != "action" else m.group(2)}"', html)
    html = html.replace('<html lang=', f'<html data-depth="{depth}" lang=', 1)
    return html


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', choices=['production', 'staging', 'preview'], default='staging')
    ap.add_argument('--out')
    args = ap.parse_args()
    target = args.target
    out = args.out or OUT[target]
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    site = load_site_data()
    import sg_text
    sg_text.set_site(site)
    pages = load_pages()
    by_url = {p.url: p for p in pages}
    posts = [p for p in pages if p.type == 'blog']

    css = build_css(target)
    js = open(os.path.join(HERE, 'site.js'), encoding='utf-8').read()
    ch = hashlib.sha256(css.encode()).hexdigest()[:10]
    jh = hashlib.sha256(js.encode()).hexdigest()[:10]
    assets = {'css': f'/assets/css/site.{ch}.css', 'js': f'/assets/js/site.{jh}.js', 'font': lambda f: font_url(target, f)}
    write(out + assets['css'], css)
    write(out + assets['js'], js)
    if target != 'preview':
        os.makedirs(f'{out}/assets/fonts', exist_ok=True)
        for _, file, _, _, _ in B.FONTS:
            shutil.copyfile(B.FONT_SRC[file.split('-latin')[0]] + file, f'{out}/assets/fonts/{file}')

    marks = {}
    htmls = {}
    for p in pages:
        ctx = B.Ctx(p, site, target, posts, by_url, assets)
        html = B.render(ctx, pages)
        htmls[p.url] = html
        if ctx.marks.items:
            marks[p.url] = ctx.marks.items
    htmls.update(utility_pages(site, target, assets, pages))

    rows_by_cc = {cc: area_index(pages, cc) for cc in ('ca', 'in')}
    for cc, rows in rows_by_cc.items():
        write(f'{out}{COUNTRY[cc]["base"]}areas.json', json.dumps(rows, ensure_ascii=False, separators=(',', ':')))

    for url, html in htmls.items():
        if target == 'preview':
            html = to_relative(html, url)
        path = out + (url if url.endswith('.html') else url + 'index.html')
        write(path, html)

    # site files
    write(f'{out}/robots.txt', robots_txt())
    for name, data in sitemaps(pages).items():
        write(f'{out}/{name}', data)
    head_js = re.search(r'<script>(.*?)</script>', htmls['/'], re.S).group(1)
    spec = re.search(r'<script type="speculationrules">(.*?)</script>', htmls['/'], re.S)
    hashes = [sha(head_js)] + ([sha(spec.group(1))] if spec else [])
    write(f'{out}/_headers', headers_file(hashes))
    if target != 'preview':
        functions_lib(hashes, rows_by_cc, htmls)
        write(f'{out}/_routes.json', json.dumps(ROUTES, indent=2) + '\n')
        key = indexnow_key()
        write(f'{out}/{key}.txt', key + '\n')
    shutil.copyfile(f'{BUILD}/_redirects', f'{out}/_redirects')
    # llms.txt and llms-full.txt are rebuilt from the content on every build, with site settings filled in
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, f'{BUILD}/build_llms.py', f'{ROOT}/content', tmp, f'{BUILD}/site-data.yml'], check=True,
                       stdout=subprocess.DEVNULL)
        for f in ('llms.txt', 'llms-full.txt'):
            shutil.copyfile(f'{tmp}/{f}', f'{out}/{f}')
            shutil.copyfile(f'{tmp}/{f}', f'{BUILD}/{f}')
            if re.search(r'\{\{[^}]*\}\}', open(f'{out}/{f}', encoding='utf-8').read()):
                marks.setdefault('/' + f, []).append(('site-data', f'placeholder in {f}'))
    write(f'{out}/site.webmanifest', manifest())
    icon = clean_svg(f'{LOGOS}/lifespace-icon.svg')
    write(f'{out}/favicon.svg', icon)
    write(f'{out}/assets/brand/logo-mark.svg', icon)
    write(f'{out}/assets/brand/lifespace-logo.svg', clean_svg(f'{LOGOS}/lifespace-logo-primary.svg'))
    write(f'{out}/assets/brand/lifespace-horizontal.svg', clean_svg(f'{LOGOS}/lifespace-horizontal.svg'))
    write(f'{out}/.well-known/security.txt',
          f'Contact: mailto:{site.get("general_email") or "hello@lifespaceblinds.com"}\nExpires: {(datetime.date.today() + datetime.timedelta(days=365)).isoformat()}T00:00:00Z\n'
          f'Preferred-Languages: en\nCanonical: {D}/.well-known/security.txt\n')
    if os.path.isdir(RASTER):
        for f in sorted(os.listdir(RASTER)):
            dst = {'favicon.ico': '/favicon.ico', 'apple-touch-icon.png': '/apple-touch-icon.png'}.get(f, '/assets/brand/' + f)
            if f.startswith('og-') or f in ('default.png', 'ca-en.png', 'in-en.png'):
                dst = '/assets/og/' + f.replace('og-', '')
            if f == 'og-default.svg':
                dst = '/assets/og/og-default.svg'
            os.makedirs(os.path.dirname(out + dst), exist_ok=True)
            shutil.copyfile(f'{RASTER}/{f}', out + dst)

    # report
    kinds = collections.Counter(k for v in marks.values() for k, _ in v)
    report = {'target': target, 'pages': len(pages), 'utility_pages': len(htmls) - len(pages), 'pages_with_placeholders': len(marks),
              'placeholders_by_kind': dict(kinds), 'examples': {u: v[:3] for u, v in list(marks.items())[:8]}}
    write(f'{out}/../build-report-{target}.json', json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps({k: report[k] for k in ('target', 'pages', 'utility_pages', 'pages_with_placeholders', 'placeholders_by_kind')}))
    if target == 'production' and marks:
        print('Production build stopped: owner placeholders are still on', len(marks), 'pages. See build-report-production.json.')
        sys.exit(1)


if __name__ == '__main__':
    main()
