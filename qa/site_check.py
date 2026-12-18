#!/usr/bin/env python3
"""Site-wide QA over a built target. Usage: site_check.py <build dir> [--fast]
Checks every HTML page for: dashes, banned words, leaked tokens, JSON-LD validity and FAQ parity,
HTML5 parse errors, duplicate ids, unlabelled fields, one h1, broken internal links and assets,
title/description presence, length and uniqueness, canonical, hreflang, OG tags, llms link, GTM,
inline event handlers, javascript: URLs, target=_blank without rel, mixed content, FAQ count."""
import collections, json, os, re, sys
from multiprocessing import Pool
from bs4 import BeautifulSoup
import html5lib

ROOT = sys.argv[1].rstrip('/')
FAST = '--fast' in sys.argv
D = 'https://lifespaceblinds.com'
BANNED = [r'\bfree consultation', r'\bcheap', r'\bdiscount', r'\bsale\b', r'\bdeals?\b', r'\bprices?\b', r'\bpricing\b',
          r'\baffordable\b', r'\bbook now\b', r'!', r'\{\{', r'\}\}', r'\bTODO\b', r'\bfree\b', r'\blorem\b', r'\bcost(s|ly)?\b']
UTILITY = ('404.html', 'unsubscribe/', 'thank-you/', 'service-request-received/')


def url_of(path):
    rel = os.path.relpath(path, ROOT)
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


def exists(u):
    u = u.split('#')[0].split('?')[0]
    if not u:
        return True
    p = ROOT + u
    if u.endswith('/'):
        return os.path.exists(p + 'index.html')
    return os.path.exists(p)


def check(path):
    raw = open(path, encoding='utf-8').read()
    u = url_of(path)
    util = any(x in u for x in UTILITY) or path.endswith('404.html')
    out = {'url': u, 'issues': [], 'words': collections.Counter()}
    iss = out['issues']
    for ch, nm in ((chr(0x2013), 'en dash'), (chr(0x2014), 'em dash')):
        if ch in raw:
            iss.append(f'{nm} x{raw.count(ch)}')
    s = BeautifulSoup(raw, 'html.parser')
    # head checks
    title = (s.title.string or '').strip() if s.title else ''
    desc = s.find('meta', attrs={'name': 'description'})
    desc = desc['content'].strip() if desc else ''
    out['title'], out['desc'] = title, desc
    if not title:
        iss.append('no title')
    if not desc and not util:
        iss.append('no meta description')
    canon = s.find('link', rel='canonical')
    robots = s.find('meta', attrs={'name': 'robots'})
    out['robots'] = robots['content'] if robots else ''
    if not util:
        if not canon:
            iss.append('no canonical')
        elif canon['href'] != D + u:
            iss.append(f'canonical {canon["href"]} != {D + u}')
        for prop in ('og:title', 'og:description', 'og:image', 'og:url', 'og:type'):
            if not s.find('meta', property=prop):
                iss.append('missing ' + prop)
        if not s.find('meta', attrs={'name': 'twitter:card'}):
            iss.append('missing twitter:card')
    if not s.find('link', rel='alternate', attrs={'type': 'text/plain', 'href': '/llms.txt'}):
        iss.append('missing llms.txt link')
    if 'GTM-WDH56PGW' not in raw:
        iss.append('no GTM')
    # security hygiene
    if re.search(r'\son[a-z]+\s*=', re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>|<svg[\s\S]*?</svg>', '', raw), re.I):
        iss.append('inline event handler attribute')
    if re.search(r'(href|src|action)\s*=\s*"\s*javascript:', raw, re.I):
        iss.append('javascript: URL')
    if re.search(r'(href|src)="http://', raw):
        iss.append('mixed content http:// URL')
    for a in s.find_all('a', target='_blank'):
        if 'noopener' not in (a.get('rel') or []):
            iss.append('target=_blank without noopener')
    # json-ld
    faq_ld = []
    for sc in s.find_all('script', type='application/ld+json'):
        try:
            ld = json.loads(sc.string)
        except Exception as e:
            iss.append(f'bad JSON-LD {e}')
            continue
        for n in ld.get('@graph', [ld]):
            t = n.get('@type')
            if t == 'FAQPage':
                faq_ld = n['mainEntity']
            if 'offers' in n or 'aggregateRating' in n or 'priceRange' in n:
                iss.append(f'{t} has offers/rating/price')
    def _txt(el):
        for v in el.select('.vh'):
            v.extract()
        return re.sub(r'\s+([.,;:?])', r'\1', el.get_text(' ', strip=True))
    vis = [(d.find(['h3', 'h2']).get_text(' ', strip=True), _txt(d.find(class_='a'))) for d in s.select('details.qa')]
    out['faqs'] = len(vis)
    if vis or faq_ld:
        if len(vis) != len(faq_ld):
            iss.append(f'FAQ count mismatch visible {len(vis)} schema {len(faq_ld)}')
        for (q, a), e in zip(vis, faq_ld):
            if q != e['name']:
                iss.append('FAQ question mismatch: ' + q[:50])
            if re.sub(r'\s+', ' ', a) != re.sub(r'\s+', ' ', e['acceptedAnswer']['text']):
                iss.append('FAQ answer mismatch: ' + q[:50])
    # visible text
    t2 = BeautifulSoup(raw, 'html.parser')
    for t in t2(['script', 'style', 'svg', 'template', 'noscript']):
        t.extract()
    body = t2.body or t2
    text = body.get_text(' ', strip=True)
    for w in BANNED:
        for m in re.finditer(w, text, re.I):
            ctx = text[max(0, m.start() - 40):m.end() + 40]
            out['words'][(w, ctx)] += 1
    # ids, labels, headings
    ids = [t['id'] for t in s.find_all(id=True)]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        iss.append(f'duplicate ids {dup[:5]}')
    idset = set(ids)
    for i in s.select('input,select,textarea'):
        if i.get('type') == 'hidden' or i.get('tabindex') == '-1' and i.get('name') == 'website':
            continue
        iid = i.get('id')
        lab = s.find('label', attrs={'for': iid}) if iid else None
        if not (lab or i.find_parent('label') or i.get('aria-label') or i.get('aria-labelledby')):
            iss.append(f'field without label {iid or i.get("name")}')
    for a in s.select('[aria-labelledby],[aria-describedby],[aria-controls]'):
        for attr in ('aria-labelledby', 'aria-describedby', 'aria-controls'):
            for ref in (a.get(attr) or '').split():
                if ref not in idset:
                    iss.append(f'{attr} -> missing #{ref}')
    h1 = s.find_all('h1')
    if len(h1) != 1:
        iss.append(f'h1 count {len(h1)}')
    # links and assets
    for tag, attr in (('a', 'href'), ('link', 'href'), ('script', 'src'), ('img', 'src'), ('form', 'action')):
        for el in s.find_all(tag):
            v = el.get(attr)
            if not v or not v.startswith('/') or v.startswith('//'):
                continue
            if v.startswith('/api/'):
                continue
            if not exists(v):
                iss.append(f'broken {tag} {v}')
    for a in s.find_all('a', href=True):
        h = a['href']
        if h.startswith('#') and len(h) > 1 and h[1:] not in idset:
            iss.append(f'broken in-page anchor {h}')
    # hreflang
    alts = s.find_all('link', rel='alternate', hreflang=True)
    out['hreflang'] = [(l['hreflang'], l['href']) for l in alts]
    if not util and not FAST:
        p = html5lib.HTMLParser(strict=False)
        p.parse(raw)
        if p.errors:
            iss.append(f'html5 parse errors {len(p.errors)}: {p.errors[:3]}')
    if not util and out['faqs'] < 10:
        out['few_faqs'] = out['faqs']
    return out


def main():
    files = []
    for dp, _, fs in os.walk(ROOT):
        for f in fs:
            if f.endswith('.html'):
                files.append(os.path.join(dp, f))
    files.sort()
    with Pool(2) as pool:
        res = pool.map(check, files, chunksize=8)
    titles = collections.defaultdict(list)
    descs = collections.defaultdict(list)
    allw = collections.Counter()
    bad = 0
    tlen = collections.Counter()
    dlen = collections.Counter()
    few = []
    for r in res:
        if r['issues']:
            bad += 1
        if any(x in r['url'] for x in UTILITY) or r['url'] == '/404.html':
            pass
        else:
            titles[r['title']].append(r['url'])
        if r['desc'] and not any(x in r['url'] for x in UTILITY):
            descs[r['desc']].append(r['url'])
        allw.update(r['words'])
        tl = len(r['title'])
        tlen['<=60' if tl <= 60 else '61-65' if tl <= 65 else '>65'] += 1
        dl = len(r['desc'])
        dlen['<120' if dl < 120 else '120-160' if dl <= 160 else '>160'] += 1
        if 'few_faqs' in r:
            few.append((r['url'], r['few_faqs']))
    print(f'pages checked: {len(res)}  pages with issues: {bad}')
    kinds = collections.Counter()
    for r in res:
        for i in r['issues']:
            kinds[re.sub(r'[\d/][^ ]*', '#', i)[:70]] += 1
    for k, v in kinds.most_common(40):
        print(f'  {v:4} {k}')
    shown = 0
    for r in res:
        if r['issues'] and shown < 12:
            print('  e.g.', r['url'], r['issues'][:4])
            shown += 1
    dt = {k: v for k, v in titles.items() if len(v) > 1}
    dd = {k: v for k, v in descs.items() if len(v) > 1}
    print('duplicate titles:', len(dt), list(dt.items())[:5])
    print('duplicate descriptions:', len(dd), list(dd.items())[:3])
    print('title lengths:', dict(tlen), ' description lengths:', dict(dlen))
    print('pages with fewer than 10 FAQs:', len(few), few[:15])
    byw = collections.defaultdict(list)
    for (w, ctx), n in allw.items():
        byw[w].append((n, ctx))
    for w, lst in byw.items():
        print(f'word {w!r}: {sum(n for n, _ in lst)} hits; samples:')
        for n, ctx in sorted(lst, reverse=True)[:6]:
            print('     ', n, '|', ctx)
    # hreflang reciprocity: every alternate must exist and point back
    byurl = {r['url']: r for r in res}
    recip = []
    for r in res:
        for lang, href in r.get('hreflang', []):
            tu = href.replace(D, '')
            t = byurl.get(tu)
            if not t:
                recip.append((r['url'], lang, 'target missing ' + tu))
            elif not any(h2 == D + r['url'] for _, h2 in t.get('hreflang', [])):
                recip.append((r['url'], lang, 'no return link from ' + tu))
    print('pages with hreflang:', sum(1 for r in res if r.get('hreflang')), ' reciprocity problems:', len(recip), recip[:8])
    for r in res:
        r['words'] = [[w, c, n] for (w, c), n in r['words'].items()]
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site_check_last.json'), 'w'))
    sys.exit(1 if bad or dt or dd or few or recip else 0)


if __name__ == '__main__':
    main()
