#!/usr/bin/env python3
"""Load every page at a phone width and report horizontal overflow, console errors and page errors.
Usage: overflow.py <base url> <build dir> <width> [limit]"""
import asyncio, os, sys
from playwright.async_api import async_playwright

BASE, ROOT, W = sys.argv[1], sys.argv[2].rstrip('/'), int(sys.argv[3])
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0

urls = []
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if f == 'index.html':
            rel = os.path.relpath(dp, ROOT)
            urls.append('/' if rel == '.' else '/' + rel + '/')
urls.sort()
if LIMIT:
    urls = urls[:LIMIT]

JS = """() => {
  const W = document.documentElement.clientWidth;
  const out = [];
  if (document.documentElement.scrollWidth > W + 1) {
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect();
      if (r.width && r.right > W + 1 && getComputedStyle(el).position !== 'fixed') {
        let p = el.parentElement, clipped = false;
        while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'hidden' || o === 'scroll') { clipped = true; break; } p = p.parentElement; }
        if (!clipped) out.push((el.tagName + '.' + (el.className && el.className.baseVal === undefined ? el.className : '')).slice(0, 60) + ' r=' + Math.round(r.right));
      }
      if (out.length > 4) break;
    }
  }
  return {sw: document.documentElement.scrollWidth, w: W, over: out};
}"""


async def worker(b, q, res):
    ctx = await b.new_context(viewport={'width': W, 'height': 800}, device_scale_factor=1)
    await ctx.route('**/*', lambda r: r.abort() if any(h in r.request.url for h in ('googletagmanager', 'jsdelivr', 'challenges.cloudflare')) else r.continue_())
    while q:
        u = q.pop()
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:120]))
        pg.on('console', lambda m: errs.append('console ' + m.text[:120]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        try:
            await pg.goto(BASE + u, wait_until='load', timeout=30000)
            r = await pg.evaluate(JS)
        except Exception as e:
            r = {'err': str(e)[:120]}
        res.append((u, r, errs))
        await pg.close()
    await ctx.close()


async def main():
    res = []
    q = list(urls)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or None, args=['--no-sandbox'])
        await asyncio.gather(*[worker(b, q, res) for _ in range(3)])
        await b.close()
    bad = [(u, r, e) for u, r, e in res if r.get('err') or r.get('sw', 0) > r.get('w', 0) + 1 or e]
    print(f'width {W}: pages {len(res)}, with problems {len(bad)}')
    for u, r, e in sorted(bad)[:40]:
        print(' ', u, r, e[:3])


asyncio.run(main())
