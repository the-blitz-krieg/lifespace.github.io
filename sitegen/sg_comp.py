"""Components written as {{TOKENS}} in the content (copy from build/ui-copy.md, section 4 and 5)."""
import re
from urllib.parse import quote

from sg_data import COUNTRY, CTA_BODY, TRUST
from sg_text import esc, inline, smart


def btn(text, href, cls='btn-p', extra=''):
    return f'<a class="btn {cls}" href="{esc(href)}"{extra}>{esc(text)}</a>'


def light_study_url(ctx):
    return COUNTRY[ctx.cc]['base'] + 'light-study/' if ctx.cc in COUNTRY else '/#choose'


def cta_href(ctx):
    return '#arrange' if ctx.has_form else light_study_url(ctx)


def project_href(ctx):
    """The project team form: on this page if it has one, otherwise on the country's commercial page."""
    if ctx.has_project_form:
        return '#project'
    return COUNTRY[ctx.cc]['base'] + 'commercial/#project' if ctx.cc in COUNTRY else None


def warm_or_primary(ctx):
    cls = 'btn-w' if not ctx.warm_used else 'btn-p'
    ctx.warm_used = True
    return cls


def whatsapp(ctx, place=None):
    num = re.sub(r'\D', '', ctx.site.get('WHATSAPP_IN', ''))
    text = (f'Hello LifeSpace, I’d like to arrange a Light Study in {place}.' if place else 'Hello LifeSpace, I’d like to arrange a Light Study.')
    if num:
        href = f'https://wa.me/{num}?text={quote(text)}'
        return (f'<a class="btn btn-o" href="{esc(href)}" rel="noopener" data-wa aria-label="Message the studio on WhatsApp">Message the studio</a>')
    ctx.marks.mark('site-data', 'India WhatsApp number')
    return (f'<a class="btn btn-o" href="{esc(cta_href(ctx))}" data-wa aria-label="Message the studio on WhatsApp">Message the studio</a>'
            '<mark class="tbc tbc-s" title="To confirm before launch">WhatsApp number</mark>')


def call_link(ctx, cls='btn btn-o'):
    cfg = COUNTRY[ctx.cc]
    phone = ctx.site.get(cfg['phone_key'], '')
    if not phone:
        return ''
    tel = re.sub(r'[^0-9+]', '', phone)
    return f'<a class="{cls}" href="tel:{tel}" data-call>Call {esc(phone)}</a>'


def trust(ctx):
    items = list(TRUST)
    if ctx.page.region == 'nl':
        items[3] = 'Fitted two to three weeks after you approve your plan, plus shipping time'
    if ctx.site.get('founding_year'):
        items.append('Family-run since ' + ctx.site['founding_year'])
    lis = ''.join(f'<li>{esc(t)}</li>' for t in items)
    return f'<section class="trust" aria-label="What every project includes"><div class="wrap"><ul>{lis}</ul></div></section>'


def cta_card(ctx, wa=False, project=False, label=None):
    pg = ctx.page
    loc = pg.type.startswith('location-') and pg.place
    head = f'Arrange a Light Study in {pg.place}' if loc and pg.type not in ('location-province', 'location-state') else 'See your windows at their hardest hour'
    if label and project_href(ctx):
        main = btn(label, project_href(ctx), warm_or_primary(ctx), ' data-cta="hero"')
    else:
        main = btn('Arrange a Light Study', cta_href(ctx), warm_or_primary(ctx), ' data-cta="hero"')
    sec = ''
    if wa and ctx.cc == 'in':
        sec = whatsapp(ctx, pg.place if loc else None)
    elif ctx.cc == 'ca':
        sec = call_link(ctx)
    if project and project_href(ctx):
        sec += btn('Talk to our project team', project_href(ctx), 'btn-o', ' data-cta="hero-project"')
    small = COUNTRY[ctx.cc]['cta_small'] if ctx.cc in COUNTRY else 'Most visits take an hour to an hour and a half.'
    return (f'<aside class="ctacard" aria-labelledby="cta-h"><h2 class="h3" id="cta-h">{esc(head)}</h2><p>{esc(CTA_BODY)}</p>'
            f'<div class="btnrow">{main}{sec}</div><p class="small">{esc(small)}</p></aside>')


def cta_band(ctx, label=None):
    if ctx.page.type == 'blog':
        cls = warm_or_primary(ctx)
        n = ctx.uid()
        b = btn('Arrange a Light Study', light_study_url(ctx), cls, ' data-cta="article"')
        return (f'<aside class="boxcta" aria-labelledby="bc-{n}"><h2 id="bc-{n}">Plan it in your own light</h2>'
                '<p>A Light Study brings this advice to your windows, at the hour that matters most. There’s no charge for the visit.</p>'
                f'{b}</aside>')
    cls = warm_or_primary(ctx)
    if cls == 'btn-p':
        cls = 'btn-c'
    if label and project_href(ctx):
        b = btn(label, project_href(ctx), cls, ' data-cta="band-project"')
    else:
        b = btn('Arrange a Light Study', cta_href(ctx), cls, ' data-cta="band"')
    small = COUNTRY[ctx.cc]['cta_small'] if ctx.cc in COUNTRY else 'Most visits take an hour to an hour and a half.'
    wa = whatsapp(ctx) if ctx.cc == 'in' and ctx.page.type != 'global-home' else ''
    n = ctx.uid()
    return (f'<section class="ctab" aria-labelledby="cb-{n}"><div class="wrap ctab-g"><div><h2 id="cb-{n}">See your windows at their hardest hour</h2>'
            f'<p>{esc(CTA_BODY)}</p></div><div><div class="btnrow">{b}{wa}</div><p class="small">{esc(small)}</p></div></div></section>')


# ---------------------------------------------------------------- forms
def field(fid, label, inp, req=False, help_=None):
    r = '<span class="req">Required</span>' if req else ''
    hid = f'{fid}-h' if help_ else ''
    desc = ' '.join(x for x in (hid, f'{fid}-e') if x)
    inp = inp.replace('[[DESC]]', desc)
    h = f'<p class="help" id="{hid}">{esc(help_)}</p>' if help_ else ''
    return f'<div class="f"><label for="{fid}">{esc(label)}{r}</label>{inp}{h}<p class="err" id="{fid}-e" hidden></p></div>'


def text_in(fid, name, req=False, typ='text', ac=None, mode=None, maxlen=120, ph=None, check=None):
    a = f' autocomplete="{ac}"' if ac else ''
    m = f' inputmode="{mode}"' if mode else ''
    p = f' placeholder="{esc(ph)}"' if ph else ''
    c = f' data-check="{check}"' if check else ''
    rq = ' required' if req else ''
    return f'<input id="{fid}" name="{name}" type="{typ}"{a}{m}{p}{c}{rq} maxlength="{maxlen}" aria-describedby="[[DESC]]">'


def textarea(fid, name, req=False, ph=None, maxlen=2000):
    p = f' placeholder="{esc(ph)}"' if ph else ''
    rq = ' required' if req else ''
    return f'<textarea id="{fid}" name="{name}" rows="4"{p}{rq} maxlength="{maxlen}" aria-describedby="[[DESC]]"></textarea>'


def select(fid, name, options, req=False, first='Choose one'):
    rq = ' required' if req else ''
    ops = f'<option value="">{esc(first)}</option>' + ''.join(f'<option>{esc(o)}</option>' for o in options)
    return f'<select id="{fid}" name="{name}"{rq} aria-describedby="[[DESC]]">{ops}</select>'


def checks(name, options, typ='checkbox'):
    return ''.join(f'<label class="cb"><input type="{typ}" name="{name}" value="{esc(o)}">{esc(o)}</label>' for o in options)


def hidden_fields(ctx, form):
    pg = ctx.page
    place = pg.place or ''
    return (f'<input type="hidden" name="form" value="{form}"><input type="hidden" name="country" value="{ctx.cc}">'
            f'<input type="hidden" name="page" value="{esc(pg.url)}"><input type="hidden" name="place" value="{esc(place)}">'
            '<input type="hidden" name="utm" value=""><input type="hidden" name="referrer" value=""><input type="hidden" name="started" value="">'
            '<div class="hp" aria-hidden="true"><label>Leave this empty<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>')


def form_shell(ctx, form, fid, heading, intro, body, button, success_h, success_b, thanks=None):
    endpoint = {'a': '/api/light-study', 'b': '/api/service-request', 'c': '/api/trade-account', 'd': '/api/project-team'}[form]
    th = f' data-thanks="{thanks}"' if thanks else ''
    turn = '<div class="ts" data-turnstile-slot></div>' if ctx.site.get('TURNSTILE_SITEKEY') else ''
    err = ('Something went wrong and your request wasn’t sent. Please try again'
           + (', or call us on ' + ctx.site['PHONE_CA'] if ctx.cc == 'ca' and ctx.site.get('PHONE_CA') else '')
           + (', or WhatsApp us on ' + ctx.site['WHATSAPP_IN'] if ctx.cc == 'in' and ctx.site.get('WHATSAPP_IN') else '') + '.')
    intro_h = f'<p class="small">{esc(intro)}</p>' if intro else ''
    return (f'<form class="form" id="{fid}" data-form="{form}" action="{endpoint}" method="post" enctype="multipart/form-data" '
            f'data-error="{esc(err)}"{th} aria-labelledby="{fid}-h"><h3 id="{fid}-h">{esc(heading)}</h3>{intro_h}{body}'
            f'{hidden_fields(ctx, form)}{turn}<button class="btn btn-p" type="submit">{esc(button)}</button>'
            '<p class="fine">We use your details only to answer you and plan your project. See our <a href="/privacy/">privacy notice</a>.</p>'
            f'<p class="err" role="alert" data-status hidden></p></form>'
            f'<div class="ok" data-ok-for="{fid}" tabindex="-1" hidden><h3>{esc(success_h)}</h3><p>{esc(success_b)}</p>'
            f'<p class="pv" data-preview-note hidden>This is a preview, so nothing was sent.</p></div>')


MARKETING = '<label class="cb"><input type="checkbox" name="marketing" value="yes">Send me occasional ideas and news from LifeSpace. You can stop at any time.</label>'


def form_a(ctx):
    n = ctx.uid()
    p = f'f{n}'
    fid = 'arrange' if not ctx.form_anchor_used else f'arrange-{n}'
    ctx.form_anchor_used = True
    cfg = COUNTRY[ctx.cc]
    india = ctx.cc == 'in'
    special = ['Patio or French doors', 'Skylights', 'Arched or odd shapes', 'Very large or tall windows', 'Windows I can’t reach'] + (['Balcony or sit-out'] if india else [])
    rows = (
        '<div class="r2">'
        + field(f'{p}-name', 'Your name', text_in(f'{p}-name', 'name', True, ac='name', maxlen=80), True)
        + field(f'{p}-phone', 'Phone', text_in(f'{p}-phone', 'phone', True, 'tel', 'tel', 'tel', 24), True, cfg['phone_help'])
        + '</div><div class="r2">'
        + field(f'{p}-email', 'Email', text_in(f'{p}-email', 'email', True, 'email', 'email', None, 120), True, 'We’ll send your Light Plan here.')
        + field(f'{p}-area', cfg['form_area'], text_in(f'{p}-area', 'area', True, ac='postal-code', maxlen=60, check='area-' + ctx.cc), True)
        + '</div>')
    lang = ''
    if ctx.page.region == 'nb':
        lang = f'<div class="f"><fieldset><legend>Preferred language</legend><div class="radios">{checks("language", ["English", "Français"], "radio")}</div></fieldset></div>'
    abroad = ''
    if india:
        abroad = (f'<label class="cb"><input type="checkbox" name="abroad" value="yes" data-reveal="{p}-abroad">I’m arranging this from abroad</label>'
                  f'<div id="{p}-abroad" hidden>' + field(f'{p}-tz', 'Your country and time zone', text_in(f'{p}-tz', 'abroad_tz', maxlen=80))
                  + '<p class="help">We can include you by video call.</p></div>')
    opt = (
        '<details class="opt"><summary class="chev">Add details about your windows<span class="req">Optional</span></summary><div class="r2">'
        + field(f'{p}-windows', 'Roughly how many windows?', select(f'{p}-windows', 'windows', ['1 to 5', '6 to 10', '11 to 20', 'More than 20', 'Not sure']))
        + field(f'{p}-rooms', 'Which rooms?', text_in(f'{p}-rooms', 'rooms', maxlen=160, ph='For example, bedrooms and the living room'))
        + '</div>'
        + field(f'{p}-hour', 'The hour that matters most', text_in(f'{p}-hour', 'hour', maxlen=120,
                                                                  ph='For example, 4:00 p.m. in the west living room' if not india else 'For example, 3:00 p.m. in the west bedroom'))
        + f'<div class="f"><fieldset><legend>Anything special?</legend><div class="ck2">{checks("special", special)}</div></fieldset></div>'
        + f'<div class="f"><fieldset><legend>Interested in {cfg["motor"]} {"shades" if not india else "blinds"}?</legend><div class="radios">{checks("motor", ["Yes", "Maybe", "No"], "radio")}</div></fieldset></div>'
        + field(f'{p}-timing', 'Any deadline?', text_in(f'{p}-timing', 'timing', maxlen=160, ph='For example, a move-in date, a renovation or a baby on the way'))
        + lang + abroad
        + field(f'{p}-photos', 'Photos of your windows', f'<input id="{p}-photos" name="photos" type="file" multiple accept="image/jpeg,image/png,image/heic,image/heif,.heic,.heif" data-check="photos" aria-describedby="[[DESC]]">', False, 'Optional. Up to 5 photos.')
        + '</details>' + MARKETING)
    thanks = cfg['base'] + 'thank-you/'
    return form_shell(ctx, 'a', fid, 'Arrange your Light Study', 'Tell us a little about your home. We’ll reply within one working day to agree a time.',
                      rows + opt, 'Request a Light Study', 'Thank you.', 'We’ve received your request and will be in touch within one working day to arrange a time that suits you.', thanks)


def form_b(ctx):
    p = f'f{ctx.uid()}'
    body = ('<div class="r2">' + field(f'{p}-name', 'Your name', text_in(f'{p}-name', 'name', True, ac='name', maxlen=80), True)
            + field(f'{p}-phone', 'Phone', text_in(f'{p}-phone', 'phone', True, 'tel', 'tel', 'tel', 24), True) + '</div>'
            + field(f'{p}-email', 'Email', text_in(f'{p}-email', 'email', True, 'email', 'email', None, 120), True)
            + field(f'{p}-addr', 'Address where the blinds are fitted', text_in(f'{p}-addr', 'address', True, ac='street-address', maxlen=200), True)
            + field(f'{p}-what', 'Which product and room', text_in(f'{p}-what', 'product_room', True, maxlen=160, ph='For example, the cellular shade in the main bedroom'), True)
            + field(f'{p}-msg', 'What’s happening', textarea(f'{p}-msg', 'message', True), True)
            + field(f'{p}-photos', 'Photos', f'<input id="{p}-photos" name="photos" type="file" multiple accept="image/jpeg,image/png,image/heic,image/heif,.heic,.heif" data-check="photos" aria-describedby="[[DESC]]">', False, 'Optional. Up to 5 photos.')
            + field(f'{p}-ref', 'Your Light Plan or order reference, if you have it', text_in(f'{p}-ref', 'reference', maxlen=60)))
    thanks = COUNTRY[ctx.cc]['base'] + 'service-request-received/'
    return form_shell(ctx, 'b', p + '-form', 'Request service', None, body, 'Send service request', 'Thank you.',
                      'We’ve received your request and will reply within one working day. If it’s covered by your five-year limited warranty, we’ll tell you what happens next.', thanks)


def form_c(ctx):
    p = f'f{ctx.uid()}'
    body = ('<div class="r2">' + field(f'{p}-name', 'Your name', text_in(f'{p}-name', 'name', True, ac='name', maxlen=80), True)
            + field(f'{p}-co', 'Practice or company', text_in(f'{p}-co', 'company', True, ac='organization', maxlen=120), True) + '</div>'
            + f'<div class="f"><fieldset><legend>Your role<span class="req">Required</span></legend><div class="radios" data-required-group>{checks("role", ["Interior designer", "Architect", "Builder or developer", "Other"], "radio")}</div></fieldset><p class="err" hidden></p></div>'
            + '<div class="r2">' + field(f'{p}-phone', 'Phone', text_in(f'{p}-phone', 'phone', True, 'tel', 'tel', 'tel', 24), True)
            + field(f'{p}-email', 'Email', text_in(f'{p}-email', 'email', True, 'email', 'email', None, 120), True) + '</div>'
            + '<div class="r2">' + field(f'{p}-city', 'City', text_in(f'{p}-city', 'city', True, ac='address-level2', maxlen=80), True)
            + field(f'{p}-web', 'Website or portfolio', text_in(f'{p}-web', 'portfolio', False, 'url', 'url', 'url', 200)) + '</div>'
            + field(f'{p}-proj', 'Current projects', textarea(f'{p}-proj', 'projects')))
    return form_shell(ctx, 'c', p + '-form', 'Open a trade account', None, body, 'Send', 'Thank you.',
                      'Our trade team will contact you within one working day.')


def form_d(ctx):
    p = f'f{ctx.uid()}'
    body = ('<div class="r2">' + field(f'{p}-name', 'Your name', text_in(f'{p}-name', 'name', True, ac='name', maxlen=80), True)
            + field(f'{p}-org', 'Organisation', text_in(f'{p}-org', 'organisation', True, ac='organization', maxlen=120), True) + '</div>'
            + '<div class="r2">' + field(f'{p}-type', 'Project type', select(f'{p}-type', 'project_type', ['Hotel or resort', 'Office', 'School or university', 'Hospital or clinic', 'Multi-unit residential', 'Other'], True), True)
            + field(f'{p}-loc', 'Location', text_in(f'{p}-loc', 'location', True, maxlen=120), True) + '</div>'
            + '<div class="r2">' + field(f'{p}-win', 'Approximate number of windows', text_in(f'{p}-win', 'windows', False, 'text', None, 'numeric', 12))
            + field(f'{p}-stage', 'Project stage', select(f'{p}-stage', 'stage', ['Design', 'Under construction', 'Occupied building'], True), True) + '</div>'
            + '<div class="r2">' + field(f'{p}-phone', 'Phone', text_in(f'{p}-phone', 'phone', True, 'tel', 'tel', 'tel', 24), True)
            + field(f'{p}-email', 'Email', text_in(f'{p}-email', 'email', True, 'email', 'email', None, 120), True) + '</div>'
            + field(f'{p}-msg', 'Message', textarea(f'{p}-msg', 'message', True), True))
    return form_shell(ctx, 'd', 'project', 'Tell us about your project', None, body, 'Send', 'Thank you.', 'Our project team will reply within one working day.')


def form_band(ctx, variant=None):
    """{{FORM_SHORT}} as its own band: Light Study request (form A), or the project team (form D) on commercial pages."""
    if variant == 'project':
        return (f'<section class="band" aria-label="Talk to our project team"><div class="wrap ag"><div class="sh"><h2>Planning a larger project?</h2>'
                '<p class="lede">Hotels, offices, schools, hospitals and multi-unit buildings work directly with our project team.</p>'
                '<p class="small">We reply to every message within one working day.</p></div><div>' + form_d(ctx) + '</div></div></section>')
    first = not ctx.form_anchor_used
    title = 'Arrange your Light Study' if first else 'Ready when you are'
    intro = ('A design consultant visits at the hour that matters, measures every window and holds fabrics to your light. You receive a written Light Plan.'
             if first else 'Ask us anything, or arrange your Light Study here.')
    small = COUNTRY[ctx.cc]['cta_small']
    return (f'<section class="band" aria-label="{esc(title)}"><div class="wrap ag"><div class="sh"><h2>{esc(title)}</h2>'
            f'<p class="lede">{esc(intro)}</p><p class="small">There’s no charge for the Light Study, and nothing is made until you approve your plan.</p>'
            f'<p class="small">{esc(small)}</p><p class="small">We reply to every message within one working day.</p></div><div>{form_a(ctx)}</div></div></section>')


def service_band(ctx):
    return ('<section class="band" id="service" aria-label="Request service"><div class="wrap ag"><div class="sh"><h2>Something not working as it should?</h2>'
            '<p class="lede">Tell us what’s happening and, if you can, send a photo. We’ll reply within one working day.</p></div><div>' + form_b(ctx) + '</div></div></section>')


def trade_band(ctx):
    key = 'TRADE_EMAIL' if ctx.cc == 'ca' else 'TRADE_EMAIL_IN'
    email = ctx.site.get(key, '')
    em = (f'<p class="small">Or email <a href="mailto:{esc(email)}">{esc(email)}</a></p>' if email
          else f'<p class="small">Or email {ctx.marks.mark("site-data", "trade email address")}</p>')
    return ('<section class="band" id="trade-account" aria-label="Open a trade account"><div class="wrap ag"><div class="sh"><h2>Work with us on your next project</h2>'
            '<p class="lede">For interior designers, architects and builders. Tell us about your practice and we’ll set up your trade account.</p>'
            + em + '</div><div>' + form_c(ctx) + '</div></div></section>')


def project_band(ctx):
    return ('<section class="band" aria-label="Planning a larger project?"><div class="wrap ag"><div class="sh"><h2>Planning a larger project?</h2>'
            '<p class="lede">Hotels, offices, schools, hospitals and multi-unit buildings work directly with our project team.</p></div><div>'
            + form_d(ctx) + '</div></div></section>')


def call_cta(ctx):
    cfg = COUNTRY[ctx.cc]
    link = call_link(ctx, 'btn btn-o')
    hours = ctx.site.get('HOURS_CA' if ctx.cc == 'ca' else 'HOURS_IN', '')
    if not link:
        link = f'<p>Call us on {ctx.marks.mark("site-data", "phone number")}</p>'
    h = f'<p class="small">{esc(hours)}, {cfg["hours_tz"]}</p>' if hours else ''
    return f'<div class="callcta"><p class="small">Prefer to talk it through?</p>{link}{h}</div>'


def review_link(ctx):
    key = 'REVIEW_LINK_CA' if ctx.cc == 'ca' else 'REVIEW_LINK_IN'
    url = ctx.site.get(key, '')
    b = (f'<a class="btn btn-o" href="{esc(url)}" rel="noopener">Leave a review</a>' if url
         else f'<p>{ctx.marks.mark("site-data", "review platform link")}</p>')
    return ('<section class="band tight"><div class="wrap"><div class="sh"><h2>Had us in your home?</h2>'
            '<p class="lede">We’d be grateful for a review once you’ve lived with your blinds for a few weeks.</p></div>' + b + '</div></section>')


def area_checker(ctx):
    cfg = COUNTRY[ctx.cc]
    n = ctx.uid()
    return (f'<div class="chk" data-area-checker><div><h3 id="ac{n}-h">Do we visit your area?</h3>'
            f'<p>{"Type your postal code or your town. We’ll show your local page." if ctx.cc == "ca" else "Type your PIN code or your town. We’ll show your local page."}</p></div>'
            f'<form action="{cfg["base"]}areas-we-serve/" method="get" role="search" aria-labelledby="ac{n}-h" data-area-form>'
            f'<label for="ac{n}-q">{esc(cfg["area_label"])}</label>'
            f'<input id="ac{n}-q" name="q" type="text" autocomplete="postal-code" placeholder="{esc(cfg["area_placeholder"])}" maxlength="60" spellcheck="false" data-area-q>'
            '<button class="btn" type="submit">Check</button><div class="ares" aria-live="polite" data-area-out data-nosnippet></div></form></div>')


def map_card(ctx, place):
    pg = ctx.page
    cfg = COUNTRY[ctx.cc]
    region = dict(cfg['regions']).get(pg.region, '')
    hub = pg.type in ('location-province', 'location-state')
    q = place if hub or not region or region in place else f'{place}, {region}'
    q = f'{q}, {cfg["name"]}'
    href = 'https://www.openstreetmap.org/search?query=' + quote(q)
    cap = f'The area we visit across {place}. Our consultants come to you.' if hub else f'The area we visit around {place}. Our consultants come to you.'
    return (f'<div class="mapcard"><p>{esc(cap)}</p><a class="ext" href="{esc(href)}" rel="noopener">See {esc(place)} on OpenStreetMap'
            '<span class="vh"> (external link)</span></a></div>')


def chooser(ctx, second=False):
    hid = 'choose' if not second else 'choose-2'
    return (f'<div class="chooser-w" id="{hid}"><h2 class="h3">Where is your home?</h2><div class="chooser">'
            '<a class="ch" href="/ca-en/" hreflang="en-CA" data-country="ca"><span class="n">Canada</span><span>Nova Scotia, New Brunswick, Prince Edward Island, and Newfoundland and Labrador</span><span class="go">Visit LifeSpace Canada</span></a>'
            '<a class="ch" href="/in-en/" hreflang="en-IN" data-country="in"><span class="n">India</span><span>Kerala, Tamil Nadu and Karnataka</span><span class="go">Visit LifeSpace India</span></a></div>'
            '<p class="soonrow"><span>United States · Coming soon</span><span>United Kingdom · Coming soon</span></p>'
            '<p class="small">We’ll remember your choice on this device.</p></div>')


def post_card(ctx, post, big=False):
    cat_label, cat_url = post.fm['category'].split('|')
    sw = ctx.topic_swatch(cat_url)
    rt = str(post.fm.get('reading_time', '')).replace(' min', '')
    date = ctx.fmt_date(post.fm.get('published') or post.fm.get('updated'))
    cls = 'pc big' if big else 'pc'
    desc = f'<p class="ex">{esc(smart(post.meta))}</p>' if big or True else ''
    return (f'<article class="{cls}"><p class="tp"><span class="sw sw-{sw}" aria-hidden="true"></span>{esc(cat_label)}</p>'
            f'<h3><a href="{post.url}">{esc(smart(post.h1))}</a></h3>{desc}'
            f'<p class="rd">{rt} min read · Updated {esc(date)}</p></article>')


def post_list(ctx, attrs):
    posts = [p for p in ctx.posts if p.country == ctx.cc]
    cat = attrs.get('category')
    if cat:
        posts = [p for p in posts if p.fm['category'].split('|')[1].rstrip('/').endswith('/' + cat)]
    posts.sort(key=lambda p: (str(p.fm.get('published', '')), p.url), reverse=True)
    if attrs.get('count'):
        posts = posts[:int(attrs['count'])]
    ctx.listed = [p.url for p in posts]
    return '<div class="pcards">' + ''.join(post_card(ctx, p) for p in posts) + '</div>'


def featured(ctx):
    posts = sorted([p for p in ctx.posts if p.country == ctx.cc], key=lambda p: (str(p.fm.get('published', '')), p.url), reverse=True)
    if not posts:
        return ''
    return '<div class="feat"><p class="stamp">Featured</p>' + post_card(ctx, posts[0], big=True) + '</div>'
