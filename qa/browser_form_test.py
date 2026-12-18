#!/usr/bin/env python3
"""Fill and send the Light Study form in a real browser through `wrangler pages dev`, with the site's real security headers.
Usage: browser_form_test.py http://127.0.0.1:8790"""
import asyncio, os, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_PATH') or None, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        problems = []
        pg.on('console', lambda m: problems.append(m.text) if m.type == 'error' and 'googletagmanager' not in m.text and 'Failed to load resource' not in m.text else None)
        pg.on('pageerror', lambda e: problems.append(str(e)))
        await pg.goto(BASE + '/ca-en/light-study/', wait_until='load')
        f = pg.locator('form[data-form="a"]').first
        await f.locator('input[name="name"]').fill('Browser Test')
        await f.locator('input[name="phone"]').fill('902 555 0199')
        await f.locator('input[name="email"]').fill('browser@example.com')
        await f.locator('input[name="area"]').fill('B3H 1A1')
        await pg.wait_for_timeout(3200)
        await f.locator('button[type="submit"]').click()
        await pg.wait_for_url('**/ca-en/thank-you/', timeout=15000)
        print('after submit:', pg.url.replace(BASE, ''))
        await pg.goto(BASE + '/ca-en/', wait_until='load')
        html_attrs = await pg.evaluate("Object.fromEntries([...document.documentElement.attributes].map(a=>[a.name,a.value]))")
        print('country home <html> attributes:', {k: v for k, v in html_attrs.items() if k.startswith('data-')})
        print('local line:', await pg.locator('#local-t').text_content())
        print('console or page errors (GTM blocked here is expected and filtered):', problems or 'none')
        await b.close()

asyncio.run(main())
