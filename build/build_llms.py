"""Build llms.txt and llms-full.txt for the new site from the content folder.
Run after site-data.yml is filled so contact details appear; until then tokens stay visible.
Usage: python3 build_llms.py CONTENT_DIR OUT_DIR [SITE_DATA_YML]"""
import os, re, sys
C, OUT = sys.argv[1], sys.argv[2]
DATA = sys.argv[3] if len(sys.argv) > 3 else None
DOMAIN = 'https://lifespaceblinds.com'
vals = {}
if DATA and os.path.exists(DATA):
    for line in open(DATA, encoding='utf-8'):
        m = re.match(r'\s*([A-Z_]+):\s*"(.*)"', line)
        if m and m.group(2): vals[m.group(1)] = m.group(2)
def page(u):
    p = os.path.join(C, u.strip('/'), 'index.md') if u != '/' else os.path.join(C, 'index.md')
    if not os.path.exists(p): return None
    t = open(p, encoding='utf-8').read()
    fm, body = t.split('---', 2)[1], t.split('---', 2)[2]
    g = lambda k: (re.search(r'^' + k + r': "?(.*?)"?$', fm, re.M) or [None, ''])[1]
    return {'url': u, 'title': g('title').replace(' | LifeSpace Blinds', ''), 'meta': g('meta_description'), 'type': g('type'), 'body': body}
def clean(body):
    out = []
    for line in body.splitlines():
        s = line.strip()
        if s and re.fullmatch(r'(\{\{(?!OWNER|AUTHOR|REVIEWER)[A-Z_]+[^}]*\}\}\s*)+', s): continue   # component lines, with or without attributes
        if s.startswith('{{IMAGE'): continue
        line = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: vals.get(m.group(1), m.group(0)), line)
        line = re.sub(r'\]\((/[^)]*)\)', lambda m: '](' + DOMAIN + m.group(1) + ')', line)
        out.append(line)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()
def li(p): return f'- [{p["title"]}]({DOMAIN}{p["url"]}): {p["meta"]}'
def listing(urls): return '\n'.join(li(p) for p in (page(u) for u in urls) if p)
def kids(prefix, types):
    res = []
    for d in sorted(os.listdir(os.path.join(C, prefix.strip('/')))):
        u = prefix + d + '/'
        p = page(u)
        if p and p['type'] in types: res.append(u)
    return res
core = ['light-study/', 'how-it-works/', 'warranty/', 'areas-we-serve/', 'commercial/', 'trade/', 'projects/', 'reviews/', 'about/', 'contact/', 'safety/', 'accessibility/', 'careers/']
parts = ['# LifeSpace Blinds', '',
 '> LifeSpace Blinds is a family-run window covering company headquartered in Halifax, Nova Scotia, with teams in Atlantic Canada and South India. It plans, measures and fits made-to-measure blinds, shades, shutters and motorized shading for homes and commercial projects. Every project starts with a Light Study, an in-home visit at the hour a room needs the most help, followed by a written Light Plan for every window. There is no charge for the Light Study. Every project is quoted window by window in the written Light Plan, nothing is made until the client approves it, and LifeSpace\'s own team fits everything, usually two to three weeks after approval. Every blind, shade and shutter carries a five-year limited warranty.', '',
 'LifeSpace currently serves Nova Scotia, New Brunswick, Prince Edward Island, and Newfoundland and Labrador in Canada, and Kerala, Tamil Nadu and Karnataka in India. The United States and the United Kingdom are next.', '',
 '## Start here', listing(['/', '/about/']), '']
for cc, name, regions in (('/ca-en/', 'Canada', ['ns', 'nb', 'pei', 'nl']), ('/in-en/', 'India', ['kl', 'tn', 'ka'])):
    parts += [f'## {name}', listing([cc] + [cc + c for c in core]), '',
              f'### {name}: products', listing(kids(cc, {'product-hub', 'product'})), '',
              f'### {name}: places we serve', listing([cc + r + '/' for r in regions] + [u for r in regions for u in kids(cc + r + '/', {'location-city', 'location-region'})]), '',
              f'### {name}: advice', listing([cc + 'blog/'] + kids(cc + 'blog/topic/', {'blog-category'})), '']
parts += ['## Policies', listing(['/privacy/', '/terms/', '/accessibility/']), '',
          '## Optional', f'- [Full text of the main pages]({DOMAIN}/llms-full.txt): the home, about, Light Study, product and policy pages in full.', '']
open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(parts))
full = ['# LifeSpace Blinds: full text of the main pages', '', parts[2], '']
order = ['/', '/about/'] + [cc + c for cc in ('/ca-en/', '/in-en/') for c in [''] + core] + \
        [u for cc in ('/ca-en/', '/in-en/') for u in kids(cc, {'product-hub', 'product'})] + ['/privacy/', '/terms/', '/accessibility/']
seen = set()
for u in order:
    if u in seen: continue
    seen.add(u); p = page(u)
    if not p: continue
    full += ['', '---', '', f'URL: {DOMAIN}{u}', '', clean(p['body'])]
open(os.path.join(OUT, 'llms-full.txt'), 'w', encoding='utf-8').write('\n'.join(full) + '\n')
left = sorted(set(re.findall(r'\{\{[^}]*\}\}', open(os.path.join(OUT, 'llms-full.txt'), encoding='utf-8').read())))
print('llms.txt lines:', len('\n'.join(parts).splitlines()), '| llms-full.txt pages:', len(seen))
if left:
    print('WARNING: fill these before launch, then run again:', len(left), 'placeholders, e.g.', left[:5])
