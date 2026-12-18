#!/usr/bin/env python3
"""Tell Bing, Yandex, Seznam, Naver and the other IndexNow engines which pages changed.

Usage (after a deploy):
    python3 tools/indexnow.py public                       # every URL in the sitemaps
    python3 tools/indexnow.py public --since 2026-12-01    # only URLs whose <lastmod> is on or after that date
    python3 tools/indexnow.py public --dry-run             # list what would be sent

The key is in build/indexnow-key.txt and is published by the build as /<key>.txt.
If Cloudflare Crawler Hints is switched on (Caching > Configuration), Cloudflare sends IndexNow pings by itself and this
script is only needed for a manual push. Google does not use IndexNow; it reads sitemap.xml (submit it in Search Console).
"""
import argparse
import glob
import json
import os
import re
import sys
import urllib.request

HOST = 'lifespaceblinds.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('build_dir')
    ap.add_argument('--since', help='YYYY-MM-DD: only URLs with a lastmod on or after this date')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    key = open(os.path.join(ROOT, 'build', 'indexnow-key.txt')).read().strip()
    if not re.fullmatch(r'[a-f0-9]{32}', key):
        sys.exit('build/indexnow-key.txt does not hold a valid key')
    if not os.path.exists(os.path.join(a.build_dir, f'{key}.txt')):
        sys.exit(f'{key}.txt is missing from {a.build_dir}: build the site first')
    urls = []
    for f in sorted(glob.glob(os.path.join(a.build_dir, 'sitemap-*.xml'))):
        xml = open(f, encoding='utf-8').read()
        for block in re.findall(r'<url>(.*?)</url>', xml, re.S):
            loc = re.search(r'<loc>(.*?)</loc>', block).group(1)
            mod = re.search(r'<lastmod>(.*?)</lastmod>', block)
            if a.since and (not mod or mod.group(1)[:10] < a.since):
                continue
            if loc.startswith(f'https://{HOST}/'):
                urls.append(loc)
    urls = sorted(set(urls))
    print(f'{len(urls)} URLs')
    if a.dry_run or not urls:
        print('\n'.join(urls[:50]))
        return
    for i in range(0, len(urls), 10000):
        body = json.dumps({'host': HOST, 'key': key, 'keyLocation': f'https://{HOST}/{key}.txt', 'urlList': urls[i:i + 10000]}).encode()
        req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, method='POST',
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        with urllib.request.urlopen(req, timeout=30) as r:
            print('IndexNow answered', r.status)


if __name__ == '__main__':
    main()
