# LifeSpace Blinds: developer handoff

Version 1, 8 December 2026. Stage 1: Atlantic Canada and South India.

This is everything a developer needs to turn the content into the website. The words are finished and checked; the job now is templates, components, hosting and launch. Design (logo, colours, type, layouts) is not part of this package.

## 1. What's in the package

| Path | What it is |
| --- | --- |
| `content/` | 726 pages, one Markdown file per page at `content/<url>/index.md`, with YAML frontmatter |
| `build/ui-copy.md` | Every word that isn't in a page file: header, footer, components, forms, messages, utility pages, cookie banner |
| `build/site-data.yml` | Contact details and settings behind every `{{TOKEN}}`; the owner fills the empty values |
| `build/robots.txt` | Ready to publish at the site root |
| `build/llms.txt`, `build/llms-full.txt` | Ready to publish at the site root; rebuild them with `build/build_llms.py` once site-data.yml is filled |
| `build/_redirects` | The 301 map in Cloudflare Pages and Netlify format |
| `REDIRECTS_301.csv`, `REDIRECTS_README.md` | The same map as a spreadsheet, and how to serve and test it |
| `OWNER_INPUTS.md` | What the owner still has to supply before launch |

## 2. Ground rules

1. Don't change the copy. If something reads wrong or breaks a layout, raise it; don't rewrite it.
2. No prices anywhere: not in templates, image text, alt text, meta tags or structured data. No `priceRange`, no `Offer`, no price filters.
3. No em dashes or en dashes in templates, interface text or code comments that reach the page.
4. Calls to action use the wording in ui-copy.md: "Arrange a Light Study", "Request a Light Study" (form button), "Message the studio" (WhatsApp). Never "Book now" or "free consultation".
5. Nothing that looks like a placeholder may reach a live page. The build fails if any `{{OWNER: ...}}`, `{{AUTHOR: ...}}`, `{{REVIEWER: ...}}` or empty site-data value is left in a page being published.

## 3. Stack and hosting

- The content is plain Markdown (GitHub Flavored, with tables) and YAML frontmatter, so any static site generator works: Eleventy, Astro, Hugo or a short Python build. Output one `index.html` per folder so every URL ends in a slash.
- The output must run on GitHub Pages. GitHub Pages can't send 301 redirects or custom headers, so either put Cloudflare in front of it (Bulk Redirects, host and https rules, security headers) or deploy the same output to Cloudflare Pages or Netlify. See REDIRECTS_README.md.
- GitHub Pages also can't receive forms. Forms post to a form service or the owner's CRM (section 11).
- No content is rendered in the browser with JavaScript. Every word, link, FAQ answer and JSON-LD block is in the HTML the server sends.

## 4. URLs

- The `url` field is the page address and matches the folder. Lowercase, hyphens, trailing slash, https, one host (www or bare domain, owner's choice; the files assume www).
- Global: `/` (country chooser), `/about/`, `/privacy/`, `/terms/`, `/accessibility/`.
- Canada `/ca-en/` and India `/in-en/`: home, core pages (`light-study/`, `how-it-works/`, `areas-we-serve/`, `warranty/`, `contact/`, `about/`, `trade/`, `commercial/`, `projects/`, `reviews/`, `safety/`, `accessibility/`, `careers/`), product pages (`/ca-en/cellular-shades/`), regions (`/ca-en/ns/`, `/ca-en/nb/`, `/ca-en/pei/`, `/ca-en/nl/`, `/in-en/kl/`, `/in-en/tn/`, `/in-en/ka/`), places under their region (`/ca-en/ns/halifax/`), the blog (`/ca-en/blog/`), topics (`/ca-en/blog/topic/<topic>/`) and posts (`/ca-en/blog/<slug>/`).
- Utility pages are not in the content folder: `/404.html` (GitHub Pages serves it for missing URLs), and noindex pages such as `/ca-en/thank-you/`, `/in-en/thank-you/`, `/ca-en/service-request-received/`, `/in-en/service-request-received/` and `/unsubscribe/`. Their copy is in ui-copy.md, section 7.
- No automatic redirects by visitor location. Visitors and crawlers choose a country; the choice is remembered (a necessary cookie).

## 5. Page types

All pages share one layout: header, breadcrumb, the page body in the order written, footer. The `type` field only changes the header context, breadcrumb rule and structured data.

| Type | Pages | Notes |
| --- | --- | --- |
| global-home | 1 | Country chooser, neutral header naming both countries |
| global-about, global-legal | 1, 3 | Neutral header; `lang="en"` |
| country-home | 2 | |
| core-conversion | 2 | The two Light Study pages |
| core | 22 | Contact, how it works, warranty, trade, commercial, projects, reviews, safety, accessibility, careers, about, areas we serve |
| product-hub, product | 2, 40 | |
| location-province, location-state, location-region | 4, 3, 6 | |
| location-city, location-town, location-resort-town, location-community | 59, 403, 31, 2 | |
| blog-home, blog-category, blog | 2, 18, 125 | |

## 6. Frontmatter: what to render

| Field | Pages | Use |
| --- | --- | --- |
| `url` | all | Canonical address |
| `type` | all | Template choice (section 5) |
| `locale` | all | `en-CA` and `en-IN` become `<html lang>`; `x-default` pages use `lang="en"`. Also `og:locale` (en_CA, en_IN) |
| `title` | all | The `<title>` exactly as written. The brand suffix is already there where it belongs; never append anything |
| `meta_description` | all | `<meta name="description">` and `og:description` |
| `h1` | all | Matches the `# ` heading at the top of every body (checked on all 726). Render the body's heading as the only H1 |
| `breadcrumb` | 528 | List of `"Label|/url/"`. Where it's missing: blog posts are Country, Advice, topic (from `category`), post; core pages are Country, page; global pages are Home, page |
| `parent`, `children`, `related` | location and other pages | Navigation data for breadcrumbs, the area checker and sitemaps. The body already holds the links a reader needs, so don't add a second related-links block |
| `hreflang` | 69 | Map of language code to URL. Output a `<link rel="alternate" hreflang>` for every entry, on every page in the set (sets are symmetric and include the page itself; checked) |
| `schema` | all | Which JSON-LD types to output (appendix A). Location entries read like `Service (areaServed Halifax, Nova Scotia)`: use the text after `areaServed` |
| `category` | blog | `"Label|/url/"`: the topic link on the post and in its breadcrumb |
| `author`, `reviewed_by` | blog | Byline and reviewer. Placeholders until the owner names real people (see OWNER_INPUTS.md) |
| `published`, `updated` | blog; `updated` on all | Visible "Updated" date on posts; `dateModified`; sitemap `lastmod` |
| `reading_time` | blog | "8 min read" |
| `index: false` | 2 | The two projects pages: `noindex, follow`, left out of the sitemap and the menus until there are at least 10 real projects or reviews (`index_note`) |
| `confirm`, `lead_angle`, `depth`, `primary_keyword`, `secondary_keywords`, `wave`, `index_note` | various | Editorial notes. Never output them. `wave` is the batch a page was written in; it can be used to hold a group of pages back at launch |

## 7. Page bodies

- Render the Markdown as written: headings, paragraphs, lists, bold, tables and links. Internal links are root-relative with a trailing slash.
- **FAQ blocks.** On every page, an H2 whose text contains "Questions" or "FAQ" starts the FAQ block. Each H3 after it is a question; everything up to the next H3 or H2 is its answer. Show the answers in the HTML (an accordion is fine if the text is in the page source), and output FAQPage JSON-LD with the same words.
- **Tokens on their own line** are components (section 8). **Tokens inside a sentence** (`{{PHONE_CA}}` and the other contact tokens) are replaced with site-data values.
- **Images.** `{{IMAGE: what the photo shows | alt text}}` marks a photo slot. Use the second part as the alt text. All 127 slots are in blog posts. A slot without a photo renders nothing; the first photo in a post is its `og:image` and card image.
- **External links** get `rel="noopener"`. If they open a new tab, add the "Opens in a new tab" label from ui-copy.md.
- **Tables** need a wrapper that scrolls sideways on small screens, with the first column kept visible if possible.

## 8. Components

Copy for every component is in ui-copy.md, section 4. Attributes come in the token, for example `{{PROOF_REVIEWS place="Halifax" max=3}}`.

| Token | Pages (uses) | Attributes | Behaviour |
| --- | --- | --- | --- |
| `{{COUNTRY_CHOOSER}}` | 1 (2) | | Canada and India links; US and UK shown as coming soon, not linked |
| `{{CTA_BOOK}}` | 709 (710) | `label` (2 pages) | Light Study call to action, linking to the page's form or the Light Study page. With `label="Talk to our project team"` the button opens form D instead |
| `{{TRUST_STRIP}}` | 510 | | Four short facts; "plus shipping time" on Newfoundland and Labrador and island pages; fifth item only after the owner confirms the founding year |
| `{{FORM_SHORT}}` | 594 (598) | `variant="project"` (2 pages) | Form A, or form D with the project variant |
| `{{AREA_CHECKER}}` | 6 | | Postal code, PIN code or town lookup (below) |
| `{{MAP place="..."}}` | 508 | `place` | The service area around the place. Never a pin that suggests an office there |
| `{{PROOF_REVIEWS}}` | 516 | `place`, `max` | Real reviews only. Hidden when there are none |
| `{{PROOF_PROJECTS}}` | 72 | `place`, `product`, `sector`, `max` | Published projects. Hidden when there are none |
| `{{PROJECT_FILTERS place room product}}` | 2 | filter names | Filters on the projects pages |
| `{{CTA_REVIEW_LINK}}` | 2 | | Link to the review platform from site-data |
| `{{FEATURED_POST}}` | 2 | | Newest post, or one the owner pins |
| `{{POST_LIST}}` | 20 | `category`, `sort`, `count`, `images` | Built from blog frontmatter at build time, so topic pages update when posts are added |
| `{{CTA_WHATSAPP}}` | 415 | | India only. `https://wa.me/<number>?text=<prefill>` with the page's place name |
| `{{CTA_CALL}}` | 3 | | `tel:` link with hours |
| `{{CTA_SERVICE_REQUEST}}` | 2 (4) | | Form B (the two warranty pages) |
| `{{CTA_TRADE_ACCOUNT}}` | 2 (4) | | Form C (the two trade pages) |
| `{{CTA_PROJECT_TEAM}}` | 1 | | Form D (global About page) |

**Area checker data.** Build a JSON index at build time from the location pages: page URL, region, and the place names listed in each page's "Areas we serve" or "Places we serve" section (those lists are checked against the owner's workbooks and contain no search-only names). Postal codes need a lookup table: Canadian forward sortation areas (the first three characters) and Indian PIN codes can be mapped to pages from the public Canada Post and India Post directories. Until that table exists, the checker matches place names only.

**Map.** A static map image (or a light embed loaded on click) keeps 508 pages fast. Show the area served, include the map provider's attribution, and give it the alt text from ui-copy.md.

## 9. Navigation

- Header, products menu and footer for each country are in ui-copy.md, sections 1 and 2. Global pages use a neutral header with both countries.
- The Projects link stays hidden until the projects pages go live.
- The country switch goes to the same page in the other country when an hreflang partner exists, and to that country's home otherwise.

## 10. Search, answer engines and structured data

- `<link rel="canonical">` to the page's own absolute https URL on every page.
- Robots meta: `index, follow` by default; `noindex, follow` on the two projects pages and all utility pages.
- Open Graph and social cards: title, description, URL, locale, and an image (first photo in posts; a default brand image the owner supplies for other pages).
- XML sitemaps: an index at `/sitemap.xml` pointing to one sitemap for the global pages and one per country. `lastmod` from `updated`. Leave out noindex pages and utility pages.
- `robots.txt`, `llms.txt` and `llms-full.txt` from the build folder go at the site root. Rebuild the llms files at every release with `python3 build/build_llms.py content build build/site-data.yml`; it warns about any placeholder still left.
- JSON-LD: templates in appendix A, one `@graph` per page, using the types in each page's `schema` field. Validate a sample of every type with the Schema.org validator and Google's Rich Results Test.
- Register the site in Google Search Console and Bing Webmaster Tools for both country folders, and submit the sitemap index.

## 11. Forms and messages

- Four forms (ui-copy.md, section 5): A Light Study request, B service request, C trade account, D project team.
- Routing: Canada pages to the Canada inbox or CRM, India pages to the India inbox, CRM and WhatsApp Business account. Send hidden fields with every submission: page URL, country, the page's place name, UTM tags and referrer.
- Spam: a hidden honeypot field, a minimum time on the form, and server-side checks. Avoid puzzle CAPTCHAs; if more is needed, use an invisible check such as Cloudflare Turnstile.
- Photo uploads: up to 5 files, 10 MB each, JPG, PNG or HEIC.
- Consent: the marketing tick box is separate from sending the form and unticked by default. Store what the visitor agreed to, the wording shown, the page and the time. Canada's anti-spam law (CASL) and India's Digital Personal Data Protection Act, 2023 both apply; the owner's lawyer should approve the final consent wording and privacy notice.
- Messages M1 to M9 (ui-copy.md, section 6) are sent by the CRM or email platform. WhatsApp messages that LifeSpace starts must use templates approved in the WhatsApp Business Platform.
- After a successful send, go to the matching thank-you page so the conversion can be counted.

## 12. Analytics and cookies

- Google Tag Manager in the `<head>` and its `<noscript>` frame straight after `<body>`.
- Before GTM loads, set Google consent defaults to denied for analytics and advertising storage. The cookie banner (ui-copy.md, section 8) updates them when the visitor chooses.
- GA4 through GTM. Events: `generate_lead` (form A, B, C, D sent, with form name and country), `click_to_call`, `whatsapp_click`, `area_check` (with the result), `cta_click` (button location), `country_switch`.
- Never send names, emails, phone numbers or messages to analytics.

## 13. Accessibility

The accessibility statements promise WCAG 2.1 level AA. That covers templates, menus, forms, the area checker, the map, filters, the cookie banner and FAQ accordions: keyboard use, visible focus, labels and error messages tied to fields, contrast, text resizing to 200 percent, reduced motion, and a skip link. Test with axe or Lighthouse and with a screen reader (VoiceOver or NVDA) before launch.

## 14. Speed and security

- Targets: Largest Contentful Paint under 2.5 seconds, Interaction to Next Paint under 200 milliseconds, Cumulative Layout Shift under 0.1, on mobile.
- Images in AVIF or WebP with width and height set; lazy-load everything below the first screen; self-host fonts with `font-display: swap`.
- Through Cloudflare or the host: HTTPS everywhere, HSTS, `X-Content-Type-Options: nosniff`, a referrer policy, a permissions policy, and a content security policy that allows GTM and GA4.

## 15. Adding blog posts every week

From 14 December, ten new posts a week arrive as new folders in the same format. Drop them into `content/ca-en/blog/` or `content/in-en/blog/`, build and deploy. Topic pages, the blog homes, sitemaps and llms files update from the frontmatter; nothing else needs touching.

## 16. Launch checklist

Before launch:
- [ ] site-data.yml filled; the build reports no placeholders on any page being published
- [ ] Owner confirmations answered and applied (OWNER_INPUTS.md)
- [ ] Legal review done for the privacy notice, terms, accessibility and safety pages, consent wording and the three safety posts flagged in OWNER_INPUTS.md
- [ ] Real names and photos for blog authors and reviewers, or the posts held back
- [ ] Photos in place, each with its alt text
- [ ] All four forms tested end to end in both countries, including uploads, routing, thank-you pages and messages M1 and M9
- [ ] Every old URL tested: one 301, then a 200 (REDIRECTS_README.md)
- [ ] hreflang, canonical and robots meta checked on a sample of every page type
- [ ] JSON-LD validated for every type; no price, offer or rating properties anywhere
- [ ] No internal link returns an error; 404 page works
- [ ] Cookie banner blocks analytics until consent; GA4 events arrive after consent
- [ ] Accessibility and speed targets met on mobile
- [ ] Projects pages noindex and out of the menus

After launch:
- [ ] Sitemap index submitted to Google Search Console and Bing Webmaster Tools
- [ ] Search Console checked weekly for crawl errors and old URLs still being visited
- [ ] Google Business Profiles linked to the right country pages

## 17. Decisions the owner needs to make for the build

1. www or bare domain.
2. Hosting: GitHub Pages behind Cloudflare, or Cloudflare Pages or Netlify.
3. Form service or CRM, and the inbox for each country.
4. WhatsApp Business number and provider for India.
5. GTM container and GA4 property.
6. Review platforms (for example a Google Business Profile in each country).
7. Logo, brand colours and type, and a default social sharing image.

## Appendix A: JSON-LD templates

Values in angle brackets come from the page; `{{TOKENS}}` from site-data.yml. Leave out any property whose value isn't confirmed. Never add `priceRange`, `offers`, `aggregateRating` or `review`.

**Organization.** Full node on pages whose `schema` list names it (global home, country homes, About and Contact pages); everywhere else, refer to it by `@id`.

```json
{
  "@type": "Organization",
  "@id": "https://www.lifespaceblinds.com/#organization",
  "name": "LifeSpace Blinds",
  "url": "https://www.lifespaceblinds.com/",
  "logo": "https://www.lifespaceblinds.com/<logo path>",
  "slogan": "Every hour, exactly right.",
  "foundingDate": "<only once the owner confirms the year>",
  "contactPoint": [
    { "@type": "ContactPoint", "contactType": "customer service", "telephone": "{{PHONE_CA}}", "areaServed": "CA", "availableLanguage": ["English", "French"] },
    { "@type": "ContactPoint", "contactType": "customer service", "telephone": "{{PHONE_IN}}", "areaServed": "IN", "availableLanguage": ["English", "<LANGUAGES_IN>"] }
  ],
  "sameAs": ["<the owner's official profiles>"]
}
```

**WebSite** (global home only).

```json
{ "@type": "WebSite", "@id": "https://www.lifespaceblinds.com/#website", "url": "https://www.lifespaceblinds.com/", "name": "LifeSpace Blinds", "publisher": { "@id": "https://www.lifespaceblinds.com/#organization" }, "inLanguage": ["en-CA", "en-IN"] }
```

**The page node** (every page). Use the page type from the `schema` list (WebPage, ContactPage, AboutPage, CollectionPage); for blog posts and other pages without one, WebPage.

```json
{
  "@type": "<WebPage | ContactPage | AboutPage | CollectionPage>",
  "@id": "<absolute url>#webpage",
  "url": "<absolute url>",
  "name": "<title>",
  "description": "<meta_description>",
  "inLanguage": "<locale, or en for x-default>",
  "isPartOf": { "@id": "https://www.lifespaceblinds.com/#website" },
  "breadcrumb": { "@id": "<absolute url>#breadcrumb" },
  "dateModified": "<updated>"
}
```

On blog posts, add `"reviewedBy": { "@type": "Person", "name": "<reviewer>" }` and `"lastReviewed": "<updated>"` to this node.

**BreadcrumbList.**

```json
{ "@type": "BreadcrumbList", "@id": "<absolute url>#breadcrumb", "itemListElement": [
  { "@type": "ListItem", "position": 1, "name": "<label>", "item": "<absolute url>" }
] }
```

**Service** (product pages and location pages).

```json
{
  "@type": "Service",
  "@id": "<absolute url>#service",
  "name": "<h1>",
  "serviceType": "<primary_keyword>",
  "url": "<absolute url>",
  "provider": { "@id": "https://www.lifespaceblinds.com/#organization" },
  "areaServed": { "@type": "<City for city and town pages, AdministrativeArea for provinces, states and regions>", "name": "<text after areaServed in the schema field>" }
}
```

Product pages have no `areaServed` in their `schema` field: use the four Atlantic provinces on Canada pages and Kerala, Tamil Nadu and Karnataka on India pages.

**FAQPage** (every page).

```json
{ "@type": "FAQPage", "@id": "<absolute url>#faq", "mainEntity": [
  { "@type": "Question", "name": "<H3 question>", "acceptedAnswer": { "@type": "Answer", "text": "<the answer exactly as shown on the page>" } }
] }
```

Google now shows FAQ rich results only for a small group of government and health sites, but the markup still helps other search and answer engines read the page. Keep it, and keep it identical to the visible text.

**BlogPosting** (blog posts).

```json
{
  "@type": "BlogPosting",
  "@id": "<absolute url>#article",
  "headline": "<h1>",
  "description": "<meta_description>",
  "image": ["<first photo>"],
  "datePublished": "<published>",
  "dateModified": "<updated>",
  "author": { "@type": "Person", "name": "<author>", "jobTitle": "<role>" },
  "publisher": { "@id": "https://www.lifespaceblinds.com/#organization" },
  "mainEntityOfPage": { "@id": "<absolute url>#webpage" },
  "articleSection": "<category label>",
  "inLanguage": "<locale>"
}
```

**Blog** (the two blog homes): `@type` Blog, `name` from the H1, `publisher` by `@id`, and `blogPost` listing the `@id` of the newest posts shown.

**LocalBusiness** (only on /ca-en/contact/, and only once the Halifax address is confirmed): `@type` HomeAndConstructionBusiness, with `name`, `address` (PostalAddress), `telephone`, `openingHoursSpecification`, `areaServed` and `parentOrganization` pointing to the Organization `@id`. No `priceRange`.

## Appendix B: inline tokens

| Token | Where |
| --- | --- |
| `{{PHONE_CA}}`, `{{HQ_ADDRESS_HALIFAX}}`, `{{HOURS_CA}}`, `{{TRADE_EMAIL}}` | /ca-en/contact/ |
| `{{WHATSAPP_IN}}`, `{{PHONE_IN}}`, `{{OFFICE_ADDRESS_IN}}`, `{{HOURS_IN}}`, `{{TRADE_EMAIL_IN}}` | /in-en/contact/ |
| `{{OWNER: ...}}` | 45 places on 11 pages (privacy, terms, the accessibility, careers, reviews and safety pages); each is answered by the owner and written into the page text, not filled from site-data |
| `{{AUTHOR: ...}}`, `{{REVIEWER: ...}}` | 125 blog posts each |
| `{{IMAGE: ... | ...}}` | 127 photo slots in blog posts |
