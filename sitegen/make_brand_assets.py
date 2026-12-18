#!/usr/bin/env python3
"""Raster brand files: favicons, app icons, the schema logo and the Open Graph cards. Uses the owner's logo files unchanged."""
import asyncio, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from PIL import Image
import sg_main as M
from sg_scenes import HALIFAX, INDIA, hour_css

OUT = f'{M.ROOT}/brand/raster'
FONTS = ''.join(f'@font-face{{font-family:"{f}";src:url(file://{M.B.FONT_SRC[file.split("-latin")[0]]}{file});font-weight:{w};font-style:{st}}}' for f, file, w, st, _ in M.B.FONTS)
ICON = M.clean_svg(f'{M.LOGOS}/lifespace-icon.svg')
STACKED = M.clean_svg(f'{M.LOGOS}/lifespace-logo-primary.svg')
HORIZ = M.clean_svg(f'{M.LOGOS}/lifespace-horizontal.svg')
BASE = '*{margin:0;box-sizing:border-box}body{width:%dpx;height:%dpx;overflow:hidden;background:#ECF0F1}'

def og_html(kind):
    css = FONTS + BASE % (1200, 630) + hour_css() + '''
    .w{display:grid;grid-template-columns:600px 600px;height:630px}.l{padding:64px 56px;display:flex;flex-direction:column;justify-content:space-between}
    .l svg{width:240px;height:auto}.h{font:400 52px/1.06 Newsreader;color:#2C3E50;letter-spacing:-.01em}.k{font:400 15px/1 "IBM Plex Mono";letter-spacing:.1em;text-transform:uppercase;color:#9A5F1F}
    .r{position:relative;background:#2C3E50}.r svg{position:absolute;inset:0;width:100%;height:100%}.u{font:400 16px/1 Urbanist;color:#5A6B7B}
    .tiles{display:grid;grid-template-columns:1fr 1fr;height:630px}.t{padding:28px 30px;display:flex;flex-direction:column;justify-content:space-between}
    .t b{font:400 28px/1 "IBM Plex Mono";font-weight:400}.t i{font:400 40px/1 Newsreader;font-style:normal}'''
    if kind == 'default':
        right = ('<div class="tiles"><div class="t" style="background:#ECD9CB;color:#2C3E50"><b>05:30</b><i>Dawn</i></div><div class="t" style="background:#FBFAF6;color:#2C3E50"><b>12:00</b><i>Daylight</i></div>'
                 '<div class="t" style="background:#D59A4A;color:#2C3E50"><b>16:00</b><i>Four O’Clock</i></div><div class="t" style="background:#2C3E50;color:#ECF0F1"><b>21:00</b><i>Midnight</i></div></div>')
        head, kick = 'Every hour, exactly right.', 'Custom blinds and shades'
    else:
        scene = HALIFAX if kind == 'ca' else INDIA
        right = f'<figure class="hour r" data-scene="{kind}"><div class="scene">{scene.replace(chr(60) + "svg viewBox=" + chr(34) + "0 0 640 540" + chr(34), chr(60) + "svg viewBox=" + chr(34) + "0 0 640 540" + chr(34) + " preserveAspectRatio=" + chr(34) + "xMidYMid slice" + chr(34), 1)}</div></figure>'
        head = 'Custom blinds and shades for Atlantic Canadian homes' if kind == 'ca' else 'Window blinds made for South Indian homes'
        kick = 'Planned at a Light Study' if kind == 'ca' else 'Planned at a Light Study'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="w"><div class="l">{HORIZ}<div><p class="k">{kick}</p><p class="h" style="margin-top:18px">{head}</p></div><p class="u">lifespaceblinds.com</p></div>{right}</div></body></html>'

def square(svg, size, bg, pad):
    inner = size - 2 * pad
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{BASE % (size, size)}body{{background:{bg};display:grid;place-items:center}}svg{{width:{inner}px;height:{inner}px}}</style></head><body>{svg}</body></html>'

async def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [('og-default.png', og_html('default'), 1200, 630), ('og-ca-en.png', og_html('ca'), 1200, 630), ('og-in-en.png', og_html('in'), 1200, 630),
            ('apple-touch-icon.png', square(ICON, 180, '#ECF0F1', 22), 180, 180), ('icon-192.png', square(ICON, 192, '#ECF0F1', 24), 192, 192),
            ('icon-512.png', square(ICON, 512, '#ECF0F1', 64), 512, 512), ('lifespace-logo-512.png', square(STACKED, 512, '#FFFFFF', 56), 512, 512),
            ('ico-48.png', square(ICON, 48, 'transparent', 0), 48, 48)]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
        for name, html, w, h in jobs:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            f = os.path.join(tempfile.gettempdir(), f'brand_{name}.html')
            open(f, 'w', encoding='utf-8').write(html.replace('body{', 'body{background:transparent;', 1) if name.startswith('ico') else html)
            await pg.goto('file://' + f)
            await pg.evaluate('document.fonts.ready')
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'{OUT}/{name}', omit_background=name.startswith('ico'))
            await pg.close()
        await b.close()
    im = Image.open(f'{OUT}/ico-48.png').convert('RGBA')
    im.save(f'{OUT}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    os.remove(f'{OUT}/ico-48.png')
    for k in ('default', 'ca-en', 'in-en'):
        Image.open(f'{OUT}/og-{k}.png').convert('RGB').save(f'{OUT}/og-{k}.png', optimize=False)
    open(f'{OUT}/og-default.svg', 'w').write(og_svg())
    print(sorted(os.listdir(OUT)))

def og_svg():
    horiz_inner = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', HORIZ.strip())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
<rect width="1200" height="630" fill="#ECF0F1"/>
<g transform="translate(56 64) scale(0.654)">{horiz_inner}</g>
<text x="56" y="330" font-family="IBM Plex Mono, monospace" font-size="15" letter-spacing="1.5" fill="#9A5F1F">CUSTOM BLINDS AND SHADES</text>
<text x="56" y="392" font-family="Newsreader, Georgia, serif" font-size="52" fill="#2C3E50">Every hour, exactly right.</text>
<text x="56" y="566" font-family="Urbanist, Arial, sans-serif" font-size="16" fill="#5A6B7B">lifespaceblinds.com</text>
<rect x="600" width="300" height="315" fill="#ECD9CB"/><rect x="900" width="300" height="315" fill="#FBFAF6"/><rect x="600" y="315" width="300" height="315" fill="#D59A4A"/><rect x="900" y="315" width="300" height="315" fill="#2C3E50"/>
<g font-family="IBM Plex Mono, monospace" font-size="28" fill="#2C3E50"><text x="630" y="56">05:30</text><text x="930" y="56">12:00</text><text x="630" y="371">16:00</text><text x="930" y="371" fill="#ECF0F1">21:00</text></g>
<g font-family="Newsreader, Georgia, serif" font-size="40" fill="#2C3E50"><text x="630" y="287">Dawn</text><text x="930" y="287">Daylight</text><text x="630" y="602">Four O’Clock</text><text x="930" y="602" fill="#ECF0F1">Midnight</text></g>
</svg>
'''

asyncio.run(main())
