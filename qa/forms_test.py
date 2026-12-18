#!/usr/bin/env python3
"""End-to-end tests for functions/api/[form].js against `wrangler pages dev` (local R2 bucket bound as LEADS).
Usage: forms_test.py http://127.0.0.1:8790 [r2 state dir]"""
import glob
import io
import json
import os
import sys
import time

import requests
from PIL import Image

BASE = sys.argv[1].rstrip('/')
STATE = sys.argv[2] if len(sys.argv) > 2 else '.wrangler/state/v3/r2'
OK_ORIGIN = {'Origin': BASE}
JSON = {'Accept': 'application/json'}


def jpeg(size=(64, 48)):
    b = io.BytesIO()
    Image.new('RGB', size, (213, 154, 74)).save(b, 'JPEG')
    return b.getvalue()


def png():
    b = io.BytesIO()
    Image.new('RGB', (10, 10), (44, 62, 80)).save(b, 'PNG')
    return b.getvalue()


def light(**over):
    d = {'name': 'Test Person', 'phone': '902 555 0123', 'email': 'test@example.com', 'area': 'B3H 1A1', 'windows': '6 to 10',
         'motor': 'Maybe', 'special': ['Skylights', 'Patio or French doors'], 'marketing': 'yes', 'form': 'a', 'country': 'ca',
         'page': '/ca-en/light-study/', 'place': '', 'utm': '', 'referrer': '', 'started': str(int(time.time() * 1000) - 60000), 'website': ''}
    d.update(over)
    return {k: v for k, v in d.items() if v is not None}


def objects():
    return sorted(p for p in glob.glob(os.path.join(STATE, '**', '*'), recursive=True) if os.path.isfile(p) and not p.endswith('.sqlite') and 'blobs' in p)


results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  [{detail}]'))


s = requests.Session()
u = BASE + '/api/light-study'

r = s.get(u)
check('GET is refused with 405 and Allow: POST', r.status_code == 405 and r.headers.get('Allow') == 'POST', r.status_code)
check('error responses carry the security headers', 'default-src' in r.headers.get('Content-Security-Policy', '') and r.headers.get('Cache-Control') == 'no-store')
r = s.post(u, data=light())
check('POST without Origin or Referer is refused (403)', r.status_code == 403, r.status_code)
r = s.post(u, data=light(), headers={'Origin': 'https://evil.example'})
check('POST from another site is refused (403)', r.status_code == 403, r.status_code)
r = s.post(u, data=light(), headers={'Referer': 'https://evil.example/x'})
check('POST with a foreign Referer is refused (403)', r.status_code == 403, r.status_code)
r = s.post(u, data=light(), headers={**OK_ORIGIN, 'Sec-Fetch-Site': 'cross-site'})
check('POST marked cross-site by the browser is refused (403)', r.status_code == 403, r.status_code)
r = s.post(u, data=json.dumps(light()), headers={**OK_ORIGIN, 'Content-Type': 'application/json'})
check('JSON bodies are refused (415)', r.status_code == 415, r.status_code)
r = s.post(BASE + '/api/not-a-form', data=light(), headers=OK_ORIGIN)
check('unknown form address gives 404', r.status_code == 404, r.status_code)

before = len(objects())
r = s.post(u, data=light(), headers={**OK_ORIGIN, **JSON})
check('valid request with JSON accept gives {"ok":true}', r.status_code == 200 and r.json() == {'ok': True}, (r.status_code, r.text[:120]))
after = objects()
check('valid request is saved in the bucket', len(after) == before + 1, (before, len(after)))
saved = None
for p in after[::-1]:
    try:
        saved = json.load(open(p, encoding='utf-8'))
        break
    except Exception:
        continue
check('saved record holds only known fields', saved and set(saved['fields']) <= {'name', 'phone', 'email', 'area', 'windows', 'motor', 'special', 'marketing'}, saved and list(saved['fields']))
check('checkbox group saved as a list', saved and saved['fields'].get('special') == ['Skylights', 'Patio or French doors'], saved and saved['fields'].get('special'))

r = s.post(u, data=light(), headers={'Referer': BASE + '/ca-en/light-study/'}, allow_redirects=False)
check('plain form post redirects 303 to the Canada thank-you page', r.status_code == 303 and r.headers.get('Location') == '/ca-en/thank-you/', (r.status_code, r.headers.get('Location')))
r = s.post(u, data=light(country='in', page='/in-en/light-study/'), headers=OK_ORIGIN, allow_redirects=False)
check('India request redirects to the India thank-you page', r.headers.get('Location') == '/in-en/thank-you/', r.headers.get('Location'))
r = s.post(BASE + '/api/service-request', data={'name': 'A B', 'phone': '+1 902 555 0123', 'email': 'a@b.co', 'address': '1 Main St', 'product_room': 'Roller, kitchen',
                                                 'message': 'Line one\nLine two', 'country': 'ca', 'started': '1'}, headers=OK_ORIGIN, allow_redirects=False)
check('service request redirects to its own confirmation page', r.headers.get('Location') == '/ca-en/service-request-received/', (r.status_code, r.headers.get('Location'), r.text[:200]))

for label, over, code in [
    ('missing required name', {'name': ''}, 'missing_name'),
    ('bad email', {'email': 'not-an-email'}, 'invalid_email'),
    ('bad phone', {'phone': 'call me maybe'}, 'invalid_phone'),
    ('option not on the form', {'windows': '1000'}, 'invalid_windows'),
    ('checkbox value not on the form', {'special': ['Skylights', '<script>alert(1)</script>']}, 'invalid_special'),
    ('field over its maximum length', {'area': 'x' * 61}, 'too_long_area'),
    ('a field sent twice', {'name': ['A', 'B']}, 'invalid_name'),
]:
    r = s.post(u, data=light(**over), headers={**OK_ORIGIN, **JSON})
    check(f'rejects {label} ({code})', r.status_code == 400 and r.json().get('error') == code, (r.status_code, r.text[:120]))

r = s.post(u, data={**light(), **{f'x{i}': '1' for i in range(90)}}, headers={**OK_ORIGIN, **JSON})
check('rejects a body with too many fields', r.status_code == 400 and r.json().get('error') == 'too_many_fields', r.text[:100])

before = len(objects())
r = s.post(u, data=light(website='http://spam.example'), headers={**OK_ORIGIN, **JSON})
check('honeypot: answers ok but keeps nothing', r.status_code == 200 and len(objects()) == before, (r.status_code, len(objects()), before))
r = s.post(u, data=light(started=str(int(time.time() * 1000))), headers={**OK_ORIGIN, **JSON})
check('sent within 3 seconds: answers ok but keeps nothing', r.status_code == 200 and len(objects()) == before, (r.status_code, len(objects()), before))

before = len(objects())
files = [('photos', ('window.jpg', jpeg(), 'image/jpeg')), ('photos', ('room.png', png(), 'image/png'))]
r = s.post(u, data=light(), files=files, headers={**OK_ORIGIN, **JSON})
check('two real photos are accepted', r.status_code == 200, r.text[:120])
check('photos and the record are stored (3 new objects)', len(objects()) == before + 3, (before, len(objects())))
r = s.post(u, data=light(), files=[('photos', ('evil.jpg', b'<html><script>alert(1)</script></html>', 'image/jpeg'))], headers={**OK_ORIGIN, **JSON})
check('a non-image named .jpg is refused (photo_type)', r.status_code == 400 and r.json().get('error') == 'photo_type', r.text[:120])
r = s.post(u, data=light(), files=[('photos', (f'p{i}.jpg', jpeg(), 'image/jpeg')) for i in range(6)], headers={**OK_ORIGIN, **JSON})
check('six photos are refused (too_many_photos)', r.status_code == 400 and r.json().get('error') == 'too_many_photos', r.text[:120])
r = s.post(BASE + '/api/trade-account', data={'name': 'A', 'company': 'C', 'role': 'Architect', 'phone': '9025550123', 'email': 'a@b.co', 'city': 'Halifax',
                                               'portfolio': 'javascript:alert(1)', 'country': 'ca'}, headers={**OK_ORIGIN, **JSON})
check('a javascript: link in the portfolio field is refused', r.status_code == 400 and r.json().get('error') == 'invalid_portfolio', r.text[:120])
r = s.post(BASE + '/api/trade-account', data={'name': 'A', 'company': 'C', 'phone': '9025550123', 'email': 'a@b.co', 'city': 'Halifax', 'country': 'ca'},
           headers={**OK_ORIGIN, **JSON})
check('trade form without the required role is refused', r.status_code == 400 and r.json().get('error') == 'missing_role', r.text[:120])
r = s.post(BASE + '/api/project-team', data={'name': 'A', 'organisation': 'O', 'project_type': 'Office', 'location': 'Halifax', 'stage': 'Design',
                                              'phone': '9025550123', 'email': 'a@b.co', 'message': 'Hi', 'windows': '120', 'country': 'ca', 'page': '/../../etc/'},
           headers={**OK_ORIGIN, **JSON})
check('project request accepted; a bad page path is dropped, not stored', r.status_code == 200, r.text[:120])
latest = max((p for p in objects()), key=os.path.getmtime)
try:
    rec = json.load(open(latest, encoding='utf-8'))
    check('stored page path is empty for the bad path', rec.get('page') == '', rec.get('page'))
except Exception as e:
    check('stored page path is empty for the bad path', False, e)

failed = [n for n, ok in results if not ok]
print(f'\n{len(results) - len(failed)} of {len(results)} checks passed')
sys.exit(1 if failed else 0)
