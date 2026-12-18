"""Site configuration, interface copy (from build/ui-copy.md) and content loading."""
import json
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the repository root
CONTENT = f'{ROOT}/content'
BUILD = f'{ROOT}/build'
D = 'https://lifespaceblinds.com'
GTM = 'GTM-WDH56PGW'


def load_site_data():
    y = yaml.safe_load(open(f'{BUILD}/site-data.yml', encoding='utf-8'))
    flat = {}
    for sec in ('canada', 'india'):
        for k, v in (y.get(sec) or {}).items():
            flat[k] = (v or '').strip() if isinstance(v, str) else v
    flat['founding_year'] = str(y['site'].get('founding_year') or '').strip()
    flat['general_email'] = y['site'].get('general_email', '')
    flat['default_author'] = (y.get('people') or {}).get('default_author') or ''
    flat['default_reviewer'] = (y.get('people') or {}).get('default_reviewer') or ''
    flat['TURNSTILE_SITEKEY'] = str((y.get('security') or {}).get('turnstile_sitekey') or '').strip()
    flat['MAP_PROVIDER'] = ''
    return flat


COUNTRY = {
    'ca': {
        'code': 'ca', 'base': '/ca-en/', 'name': 'Canada', 'lang': 'en-CA', 'og_locale': 'en_CA', 'alt_base': '/in-en/',
        'other': 'in', 'motor': 'motorized', 'regions': [('ns', 'Nova Scotia'), ('nb', 'New Brunswick'), ('pei', 'Prince Edward Island'), ('nl', 'Newfoundland and Labrador')],
        'nav_products': 'Blinds and shades', 'all_products': 'See every product', 'phone_key': 'PHONE_CA', 'business_key': 'BUSINESS_NAME_CA',
        'areas_all': 'All areas we serve', 'trade_label': 'Designers and builders',
        'menu': [
            ('Shades', [('Roller shades', 'roller-blinds'), ('Cellular shades', 'cellular-shades'), ('Roman shades', 'roman-shades'), ('Solar shades', 'solar-shades'),
                        ('Sheer shades', 'sheer-shades'), ('Zebra blinds', 'zebra-blinds'), ('Pleated shades', 'pleated-shades'), ('Woven wood shades', 'woven-wood-shades')]),
            ('Blinds and shutters', [('Wood blinds', 'wood-blinds'), ('Faux wood blinds', 'faux-wood-blinds'), ('Venetian blinds', 'venetian-blinds'),
                                     ('Vertical blinds', 'vertical-blinds'), ('Plantation shutters', 'shutters')]),
            ('By need', [('Motorized shades', 'motorized-blinds'), ('Blackout', 'blackout-blinds'), ('Cordless', 'cordless-blinds'), ('Energy-efficient', 'energy-efficient-blinds'),
                         ('Patio doors', 'patio-door-blinds'), ('Skylights', 'skylight-blinds'), ('Sunrooms', 'sunroom-blinds'), ('Arches and odd shapes', 'specialty-shape-blinds'),
                         ('Outdoor shades', 'outdoor-shades')]),
            ('For business', [('Commercial', 'commercial'), ('Designers and builders', 'trade')]),
        ],
        'area_label': 'Your postal code or town', 'area_placeholder': 'For example, B3H or Wolfville', 'form_area': 'Town or postal code',
        'phone_help': 'We’ll call or text to agree a time.', 'err_phone': 'Please check your phone number, including the area code.', 'err_postal': 'Please check your postal code.',
        'cta_small': 'Most visits take an hour to an hour and a half.', 'hours_tz': 'Atlantic Time',
        'geo': ('CA-NS', 'Halifax, Nova Scotia', '44.6488;-63.5752'),
        'region_code': {'ns': 'CA-NS', 'nb': 'CA-NB', 'pei': 'CA-PE', 'nl': 'CA-NL'},
    },
    'in': {
        'code': 'in', 'base': '/in-en/', 'name': 'India', 'lang': 'en-IN', 'og_locale': 'en_IN', 'alt_base': '/ca-en/',
        'other': 'ca', 'motor': 'motorised', 'regions': [('kl', 'Kerala'), ('tn', 'Tamil Nadu'), ('ka', 'Karnataka')],
        'nav_products': 'Blinds', 'all_products': 'See every blind', 'phone_key': 'PHONE_IN', 'business_key': 'BUSINESS_NAME_IN',
        'areas_all': 'All places we serve', 'trade_label': 'Architects and builders',
        'menu': [
            ('Blinds', [('Roller blinds', 'roller-blinds'), ('Zebra blinds', 'zebra-blinds'), ('Roman blinds', 'roman-blinds'), ('Honeycomb blinds', 'honeycomb-blinds'),
                        ('Sunscreen blinds', 'sunscreen-blinds'), ('Sheer blinds', 'sheer-blinds'), ('Pleated blinds', 'pleated-blinds'), ('Blackout blinds', 'blackout-blinds')]),
            ('Slats and shutters', [('Wooden blinds', 'wooden-blinds'), ('PVC blinds', 'pvc-blinds'), ('Venetian blinds', 'venetian-blinds'),
                                    ('Vertical blinds', 'vertical-blinds'), ('Shutters', 'shutters')]),
            ('Balconies and outdoors', [('Outdoor blinds and zip screens', 'outdoor-blinds'), ('Bamboo and chick blinds', 'bamboo-chick-blinds')]),
            ('By need', [('Motorised blinds', 'motorised-blinds')]),
            ('For business', [('Commercial', 'commercial'), ('Architects and builders', 'trade')]),
        ],
        'area_label': 'Your PIN code or town', 'area_placeholder': 'For example, 682020 or Thrissur', 'form_area': 'City, town or PIN code',
        'phone_help': 'WhatsApp number if different.', 'err_phone': 'Please check your phone number, including the country code if you’re abroad.',
        'err_postal': 'Please check your PIN code.',
        'cta_small': 'Most visits take an hour to an hour and a half. Family abroad can join by video call.', 'hours_tz': 'IST',
        'geo': None,
        'region_code': {'kl': 'IN-KL', 'tn': 'IN-TN', 'ka': 'IN-KA'},
    },
}

NAV = [('Light Study', 'light-study/'), ('How it works', 'how-it-works/'), ('Areas we serve', 'areas-we-serve/'), ('Advice', 'blog/'), ('About', 'about/')]
FOOT_COMPANY = [('About', 'about/'), ('Reviews', 'reviews/'), ('Careers', 'careers/'), ('Commercial', 'commercial/')]
FOOT_HELP = [('Light Study', 'light-study/'), ('How it works', 'how-it-works/'), ('Warranty', 'warranty/'), ('Safety', 'safety/'),
             ('Accessibility', 'accessibility/'), ('Contact', 'contact/')]
TRUST = ['No charge for the Light Study', 'Our own team fits every blind', 'Five-year limited warranty', 'Fitted two to three weeks after you approve your plan']

CTA_BODY = ('A design consultant visits at the hour that matters, measures every window and holds fabrics to your light. You receive a written Light Plan. '
            'There’s no charge for the Light Study, and nothing is made until you approve your plan.')


class Page:
    def __init__(self, path, fm, body):
        self.path = path
        self.fm = fm
        self.body = body
        self.url = fm['url']
        self.type = fm['type']
        self.locale = fm.get('locale', 'en')
        self.country = 'ca' if self.url.startswith('/ca-en/') else 'in' if self.url.startswith('/in-en/') else 'global'
        self.title = fm['title']
        self.h1 = fm['h1']
        self.meta = fm['meta_description']
        self.index = fm.get('index', True) is not False
        self.place = None
        m = re.search(r'\{\{MAP place="([^"]+)"', body)
        if m:
            self.place = m.group(1)
        self.region = None
        parts = self.url.strip('/').split('/')
        if self.country != 'global' and len(parts) >= 2 and parts[1] in dict(COUNTRY[self.country]['regions']):
            self.region = parts[1]

    @property
    def updated(self):
        return str(self.fm.get('updated', ''))


def load_pages():
    pages = []
    for dirpath, _, files in os.walk(CONTENT):
        if 'index.md' not in files:
            continue
        p = os.path.join(dirpath, 'index.md')
        t = open(p, encoding='utf-8').read()
        _, fm, body = t.split('---', 2)
        pages.append(Page(p, yaml.safe_load(fm), body.strip()))
    pages.sort(key=lambda x: x.url)
    return pages


def area_index(pages, country):
    """Place index for the area checker: page URL, name, type, listed communities and search-only localities (matched, never shown)."""
    rows = json.load(open(f'{ROOT}/data/master_rows.json', encoding='utf-8'))
    sheet = rows['canada' if country == 'ca' else 'india']
    kc = 'Communities and neighbourhoods to list on this page' if country == 'ca' else 'Places and neighbourhoods to list on this page'
    ks = [k for k in sheet[0].keys() if k.startswith('Search-only localities')][0]
    by_url = {r.get('Page URL'): r for r in sheet if r.get('Page URL')}
    out = []
    for pg in pages:
        if pg.country != country or not pg.type.startswith('location-') or pg.type in ('location-province', 'location-state'):
            continue
        name = pg.place or pg.h1
        comm = []
        sec = re.search(r'^## (?:Areas|Places) we serve[^\n]*\n(.*?)(?=^## |\Z)', pg.body, re.M | re.S)
        if sec:
            for line in sec.group(1).splitlines():
                m = re.match(r'\s*\*\*[^*]+?:\*\*\s*(.+)$', line)
                if not m:
                    continue
                txt = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', m.group(1)).strip().rstrip('.')
                depth, cur, items = 0, '', []
                for ch in txt:
                    if ch == '(':
                        depth += 1
                    elif ch == ')':
                        depth -= 1
                    if ch == ',' and depth == 0:
                        items.append(cur)
                        cur = ''
                    else:
                        cur += ch
                items.append(cur)
                comm += [re.sub(r'^(and|or)\s+', '', i.strip()) for i in items if i.strip()]
        elif by_url.get(pg.url) and by_url[pg.url].get(kc):
            comm = [x.strip() for x in str(by_url[pg.url][kc]).split(';') if x.strip()]
        so = []
        if by_url.get(pg.url) and by_url[pg.url].get(ks):
            so = [x.strip() for x in str(by_url[pg.url][ks]).split(';') if x.strip()]
        out.append({'u': pg.url, 'n': name, 'p': pg.region, 't': pg.type, 'c': comm, 's': so})
    return out
