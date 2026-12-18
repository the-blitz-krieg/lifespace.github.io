# LifeSpace Blinds website

The complete source for lifespaceblinds.com: 726 pages of content in Markdown, a small Python build that turns them into a static site, two Cloudflare Pages Functions (forms and the visitor's local page), and the checks that keep every page correct. It is built to be hosted on Cloudflare Pages from this GitHub repository.

Stage 1 covers Canada in English (`/ca-en/`: Nova Scotia, New Brunswick, Prince Edward Island, Newfoundland and Labrador) and India in English (`/in-en/`: Kerala, Tamil Nadu, Karnataka). French for Canada (`/ca-fr/`), the United Kingdom and the United States follow in later waves; the language switch already shows French as "bientôt".

---

## 1. What is built

**Pages**
- Global country chooser, About, Privacy, Terms and Accessibility; Canada and India homes; core pages (Light Study, How it works, Areas we serve, Warranty, Contact, About, Trade, Commercial, Projects, Reviews, Safety, Accessibility, Careers); 42 product pages; 7 province and state hubs; 501 location pages; 2 blog homes, 18 topic pages and 125 posts (Canada 62, India 63; the 63rd Canada post is parked for legal review).
- Utility pages: 404, thank-you and service-request confirmations for each country, unsubscribe. All noindex.

**Search, answer and generative engines (SEO, AEO, GEO)**
- Every title, meta description, canonical, robots directive, Open Graph and Twitter card tag, hreflang link and internal navigation link is in the HTML the server sends. No content depends on JavaScript.
- Titles and descriptions are written as ad copy and are unique across the site (checked on every build).
- JSON-LD on every page as one connected graph: Organization, WebSite, the page itself (WebPage, AboutPage, ContactPage or CollectionPage), BreadcrumbList, Service with areaServed, BlogPosting with author and reviewer, Blog, ItemList and FAQPage. The FAQ schema is generated from the visible questions, so the two always match. There are no prices, offers or ratings anywhere, as the brand rules require.
- At least 10 visible FAQs on every page, a short-answer callout at the top of each post, and question-led headings so answer engines can quote a clean passage.
- `llms.txt` and `llms-full.txt`, linked from every page with `<link rel="alternate" type="text/plain" title="LLMs.txt" href="/llms.txt">`.
- `robots.txt` that names and welcomes every major search engine, AI crawler, answer engine and link-preview bot, and blocks the Internet Archive, Wayback Machine, Heritrix and other archivers (case and version variants listed too).
- Sitemap index with one sitemap per section and hreflang pairs inside it; reciprocal hreflang on the 69 pages that exist in both countries, with `x-default` on the chooser.
- An IndexNow key file and a script to notify Bing, Yandex and the other IndexNow engines.

**Local SEO and location**
- Unique location pages for every town and city, each with its own communities, a day at the windows written for that place, local FAQs, and Service schema with the area it serves.
- Area checker on every country page: postal codes (Canada, by first letter) and PIN codes (India, by prefix), plus 501 towns and several thousand communities and localities from `/ca-en/areas.json` and `/in-en/areas.json`.
- The country homes suggest the visitor's local page. A Cloudflare Function reads the city Cloudflare attaches to the request and adds it to the page; the page script falls back to a place the visitor chose before, then to their time zone. Nobody is ever redirected by location, so search engines and visitors always see the page they asked for.
- Country and language switch in the header on every page, going to the same page in the other country when one exists.

**Speed**
- Static HTML, one fingerprinted CSS file and one deferred JS file (cached for a year), self-hosted WOFF2 fonts with metric-matched fallbacks, the logo inline as SVG, hero scenes drawn in SVG and switched with CSS. Lighthouse on mobile, production build: Canada home 100 performance, 100 accessibility, 100 SEO (LCP 1.7 s, CLS 0); Kochi location page 99, 100, 100; a blog post 100, 100, 100. Best practices shows 96 here only because the test machine cannot reach Google Tag Manager.
- Speculation rules prerender likely next pages on hover.

**Accessibility (WCAG 2.1 AA)**
- Skip link, landmarks, one h1 per page, labelled fields with errors tied to them, accessible names that contain the visible label, visible focus, keyboard menus, reduced motion, and brand colours used only in pairs that pass contrast. Tables stack into labelled rows on phones and keep their table semantics. Still to do before launch: a screen reader pass (VoiceOver and NVDA) and a 200 percent zoom check.
- Every page checked at 360 and 320 pixels wide for sideways scrolling: none.

**Security**
- No server, database, CMS or admin login to attack. Pages are static files; only the form endpoint and the two homes run code at the edge.
- Strict Content Security Policy: scripts only from the site itself, two inline scripts allowed by their SHA-256 hashes, Google Tag Manager and Cloudflare Turnstile; no inline styles or event handlers anywhere (checked on every page); `base-uri 'none'`, `object-src 'none'`, `frame-ancestors 'none'`, `form-action 'self'`.
- HSTS with preload, `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, a Permissions-Policy that turns off every sensitive browser feature, `Cross-Origin-Opener-Policy`, and the default open cross-origin header removed.
- Google Tag Manager runs with Custom HTML and custom JavaScript blocked (`gtm.blocklist`), so a compromised GTM account cannot inject arbitrary script. Analytics stays off until the visitor agrees (Consent Mode v2).
- The form endpoint accepts POST only, from this site only; checks size, field count, every field against the real form, email, phone and URL formats, and the true file type of each photo; drops bots through a honeypot and timing check, and Cloudflare Turnstile when switched on; never writes visitor input back into a response. 33 automated attack and validation tests pass (`qa/forms_test.py`).
- The page script writes text only with `textContent` and checks every link it builds.

**Analytics**
- GTM container `GTM-WDH56PGW` (GA4 measurement ID G-PC289PV336 is configured inside it) with Consent Mode v2 defaults set to denied. Events pushed to the data layer: `generate_lead`, `click_to_call`, `whatsapp_click`, `area_check`, `cta_click`, `country_switch`, `form_start`, `form_error`, `hour_switch`, `consent_update`. No names, emails, phone numbers or messages ever reach analytics.

**Brand files**
- `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, 192 and 512 pixel app icons, `logo-mark.svg`, the schema logo, Open Graph images for Canada, India and the default (PNG, plus `og-default.svg`). All made from the owner's logo files, which are used unchanged.

---

## 2. Repository layout

```
content/          the 726 pages: Markdown with YAML frontmatter (the copy; do not edit wording without approval)
build/            site-data.yml (owner settings), ui-copy.md, _redirects, llms files, DEVELOPER_HANDOFF.md, indexnow-key.txt
brand/            the owner's 14 logo SVGs (unchanged), fonts with their licences, rendered icons and social images
data/             the master place sheet used by the area checker
sitegen/          the build: sg_main.py (entry point), templates, components, styles and the page script
functions/        Cloudflare Pages Functions: api/[form].js (forms) and _middleware.js (local page on the homes)
functions-lib/    helpers for the Functions; headers.js, forms.js and geo.js are regenerated by every build
qa/               site_check.py, overflow.py, forms_test.py, browser_form_test.py
tools/            indexnow.py
docs/             301 redirect list and notes, owner inputs
```

## 3. Build on your own computer

```
python3 -m pip install -r requirements.txt
python3 sitegen/sg_main.py --target staging      # writes public-staging/: every page noindex, placeholders highlighted
python3 sitegen/sg_main.py --target production   # writes public/; stops with an error while any placeholder remains
```

To run it exactly as Cloudflare will, with the Functions, headers and redirects:

```
npx wrangler pages dev public-staging --port 8790
python3 -m pip install -r requirements-dev.txt && python3 -m playwright install chromium
python3 qa/site_check.py public-staging            # every page: dashes, banned words, schema, HTML, links, titles, hreflang
python3 qa/forms_test.py http://127.0.0.1:8790     # 33 form security and validation tests
python3 qa/overflow.py http://127.0.0.1:8790 public-staging 360   # sideways scrolling on phones
```

## 4. Put it live on Cloudflare Pages

Work through these in order. Nothing here needs a paid Cloudflare plan.

**GitHub**
1. Create a private repository and push this folder to it, with `main` as the default branch.
2. In the repository settings: turn on two-factor authentication for everyone with access, secret scanning with push protection, and Dependabot alerts. Protect `main` so changes arrive by pull request and the "Check site" workflow must pass.

**Cloudflare account and domain**
3. Add `lifespaceblinds.com` to Cloudflare and switch the nameservers at the registrar. Turn on two-factor authentication for the Cloudflare account.
4. DNS: turn on DNSSEC (and add the DS record at the registrar). Add CAA records that allow only the certificate authorities Cloudflare uses.
5. SSL/TLS > Edge Certificates: Always Use HTTPS on, Minimum TLS 1.2, TLS 1.3 on, Automatic HTTPS Rewrites on.

**Storage for form requests**
6. R2: create two private buckets, `lifespace-leads` and `lifespace-leads-preview`. Leave public access off. Add a lifecycle rule to delete objects after the period the privacy notice states (for example 24 months).

**Turnstile (spam protection without puzzles)**
7. Turnstile > Add widget: hostnames `lifespaceblinds.com` and the project's `pages.dev` address; widget mode Managed. Copy the site key into `build/site-data.yml` (`security.turnstile_sitekey`). Keep the secret key for step 9.

**The Pages project**
8. Workers & Pages > Create > Pages > Connect to Git, choose the repository.
   - Production branch: `main`
   - Build command: `bash build.sh`
   - Build output directory: `public`
   - Environment variable `PYTHON_VERSION` = `3.12`
   The R2 bindings come from `wrangler.toml`.
9. Settings > Variables and Secrets (production; repeat for preview with preview values):
   - `TURNSTILE_SECRET`: the Turnstile secret key (type Secret)
   - `FORM_WEBHOOK_URL`: where each request is sent (your CRM, Zapier, Make or similar), https only. Optional per country: `FORM_WEBHOOK_URL_CA`, `FORM_WEBHOOK_URL_IN`
   - `FORM_WEBHOOK_SECRET`: a long random string (type Secret); see section 5
   - Email to the inbox: `FORM_EMAIL_TO` = hello@lifespaceblinds.com, `FORM_EMAIL_FROM` = forms@mail.lifespaceblinds.com, `CF_ACCOUNT_ID`, and `CF_EMAIL_TOKEN` (an API token limited to Email Sending, type Secret). The sending subdomain mail.lifespaceblinds.com is onboarded in Email Service > Email Sending (DNS ready) and verify hello@ as a destination; the Mailbux MX records stay as they are.
   - `PRODUCTION_BRANCH`: the branch that builds the live site (main once the switch is done)
   - `ALLOWED_ORIGINS`: leave empty unless forms must be sent from another address
10. Custom domains: add `lifespaceblinds.com` (the site's address). Add `www.lifespaceblinds.com` as a proxied DNS record and a Redirect Rule: when the hostname is `www.lifespaceblinds.com`, redirect with 301 to `https://lifespaceblinds.com` with the same path and query. Then switch off GitHub Pages for the old repository so it stops serving the old site.

**Crawlers**
11. Security > Bots (also shown as AI Crawl Control): set blocking of AI bots to off, and turn off Managed robots.txt, so `robots.txt` from this site is the only one served and AI crawlers are welcome as planned. Leave Bot Fight Mode off: it can challenge AI and link-preview crawlers. Turnstile and the rules below protect the forms instead.
12. Caching > Configuration: turn on Crawler Hints, which sends IndexNow notices to Bing and others whenever pages change.

**Firewall rules (Security > WAF)**
13. Rate limiting rule: URI path starts with `/api/` and method is POST; 5 requests per 10 seconds from one IP; action Block for 10 seconds.
14. Custom rule "Block archivers": lowercase user agent contains any of `ia_archiver`, `archive.org`, `wayback`, `heritrix`, `special_archiver`, `archivebot`, `archiveteam`, `archive.today`, `archive.ph`, `archive.is`. Action Block. This enforces what `robots.txt` asks.
15. Custom rule "Forms are POST only": URI path starts with `/api/` and method is not POST. Action Block.
16. Custom rule "Probe noise": URI path contains `wp-admin`, `wp-login`, `xmlrpc.php`, `/.env`, `/.git` or `phpmyadmin`. Action Block.

**After the first production deployment**
17. HSTS preload: once every subdomain you use answers on HTTPS, submit the domain at hstspreload.org. The header already asks for it; preload covers every subdomain, so check mail and any other subdomains first.
18. Email security: publish SPF, DKIM and DMARC for whichever service sends mail from the domain. If none does, publish `v=spf1 -all` and a DMARC record with `p=reject` so nobody can send as LifeSpace.
19. Google Tag Manager: build the GA4 configuration with built-in tag templates only (custom HTML is blocked by design). Turn on Consent Mode checks so GA4 waits for `analytics_storage`. Map the data-layer events above to GA4 events and mark `generate_lead` as a key event. If Google Ads tags are added later, add their domains to the Content Security Policy in `sitegen/sg_main.py`.
20. Google Search Console and Bing Webmaster Tools: verify with a DNS TXT record and submit `https://lifespaceblinds.com/sitemap.xml`. Run `python3 tools/indexnow.py public` once.
21. Test from a phone: every form in both countries, a photo upload, the thank-you pages, the country switch, and the local-page line on both homes.

## 5. Receiving form requests

Each request is saved as JSON in R2 (`requests/YYYY/MM/<id>.json`, photos under `photos/`) and posted to the webhook as JSON:

```
{ "id", "form", "received_at", "country", "page", "place", "fields": {...}, "photos": [R2 keys],
  "consent": { "marketing", "wording", "page", "at" }, "source": { "utm", "referrer" }, "visitor_region": { "country", "region" } }
```

The request is accepted when either the bucket or the webhook takes it, so a webhook outage never loses a lead; it is refused, and the visitor told, only when both fail. Photos stay private in R2; staff open them in the Cloudflare dashboard.

The webhook request carries `X-LifeSpace-Signature: sha256=<hex>`, an HMAC-SHA256 of the raw body with `FORM_WEBHOOK_SECRET`. The receiver should recompute it and refuse anything that does not match (for example in Node: `crypto.createHmac('sha256', secret).update(rawBody).digest('hex')`, compared with `crypto.timingSafeEqual`). If requests go into a spreadsheet, store values as plain text so a value starting with `=`, `+`, `-` or `@` can never run as a formula.

## 6. Adding the weekly blog posts

Add each new post as a folder under `content/ca-en/blog/` or `content/in-en/blog/` in the same frontmatter format, open a pull request, and merge when the check passes. Topic pages, blog homes, sitemaps, `llms.txt`, `llms-full.txt`, the area index and the Function data all rebuild from the content on every build.

## 7. What still has to come from the owner

The production build refuses to publish while any of these is missing (`build-report-production.json` lists every page and item):
- `build/site-data.yml`: registered business names, phone numbers, addresses and hours for both countries, trade emails, India WhatsApp number, review links, consultant languages, the Turnstile site key, and confirmation that hello@lifespaceblinds.com exists (it is used in `security.txt`).
- Answers to the owner notes in `docs/OWNER_INPUTS.md`, including the 1980 founding year, which shows only once confirmed.
- Real blog authors and reviewers with short bios and photos, or the posts held back.
- Legal review of the privacy notice, terms, accessibility and safety pages, and the consent wording.
- Where form requests should go (webhook or CRM, per country if wanted).
- Map provider for the location pages (they currently link to OpenStreetMap).
- Real photography, each with alt text.
- The old site's page list, to finish the 301 redirect map (`docs/REDIRECTS_README.md`).
