# LifeSpace Blinds: interface copy kit

Stage 1: Canada (en-CA) and India (en-IN). Version 1, 8 December 2026.

This file holds every piece of text the website needs that isn't in a page file: the header and footer, the components written in double curly braces on the pages, forms, messages, utility pages and the cookie banner. Keys in `code` are suggestions for the developer's string files. Where Canada and India differ, both are given; where only one value is given, it applies to both.

House rules, the same as the pages: no em or en dashes; nothing about money or offers; no exclamation marks; "Arrange a Light Study" is the only call to action wording. Canada spells "motorized", India "motorised"; both use "colour" and "centre". Values in `{{CAPITALS}}` come from site settings (see site-data.yml). Values in `{curly}` are filled in for each person by the system.

## 1. Header

| Key | Canada | India |
| --- | --- | --- |
| `nav.products` | Blinds and shades | Blinds |
| `nav.light_study` | Light Study | Light Study |
| `nav.how_it_works` | How it works | How it works |
| `nav.areas` | Areas we serve | Areas we serve |
| `nav.projects` | Projects | Projects |

The Projects link stays out of the header and footer until at least 10 real projects or reviews are published (the projects pages are noindex until then).
| `nav.advice` | Advice | Advice |
| `nav.about` | About | About |
| `nav.contact` | Contact | Contact |
| `nav.cta` | Arrange a Light Study | Arrange a Light Study |
| `nav.call` | Call {{PHONE_CA}} | Call {{PHONE_IN}} |
| `nav.whatsapp` | (not shown) | WhatsApp {{WHATSAPP_IN}} |
| `nav.country` | Canada | India |
| `nav.country_change` | Change country | Change country |
| `nav.menu_open` | Open menu | Open menu |
| `nav.menu_close` | Close menu | Close menu |
| `a11y.skip` | Skip to main content | Skip to main content |

### Products menu, Canada (links under /ca-en/)

- **Shades:** Roller shades (roller-blinds), Cellular shades (cellular-shades), Roman shades (roman-shades), Solar shades (solar-shades), Sheer shades (sheer-shades), Zebra blinds (zebra-blinds), Pleated shades (pleated-shades), Woven wood shades (woven-wood-shades)
- **Blinds and shutters:** Wood blinds (wood-blinds), Faux wood blinds (faux-wood-blinds), Venetian blinds (venetian-blinds), Vertical blinds (vertical-blinds), Plantation shutters (shutters)
- **By need:** Motorized shades (motorized-blinds), Blackout (blackout-blinds), Cordless (cordless-blinds), Energy-efficient (energy-efficient-blinds), Patio doors (patio-door-blinds), Skylights (skylight-blinds), Sunrooms (sunroom-blinds), Arches and odd shapes (specialty-shape-blinds), Outdoor shades (outdoor-shades)
- **For business:** Commercial (commercial), Designers and builders (trade)
- Link at the foot of the menu: **See every product** (blinds)

### Products menu, India (links under /in-en/)

- **Blinds:** Roller blinds (roller-blinds), Zebra blinds (zebra-blinds), Roman blinds (roman-blinds), Honeycomb blinds (honeycomb-blinds), Sunscreen blinds (sunscreen-blinds), Sheer blinds (sheer-blinds), Pleated blinds (pleated-blinds), Blackout blinds (blackout-blinds)
- **Slats and shutters:** Wooden blinds (wooden-blinds), PVC blinds (pvc-blinds), Venetian blinds (venetian-blinds), Vertical blinds (vertical-blinds), Shutters (shutters)
- **Balconies and outdoors:** Outdoor blinds and zip screens (outdoor-blinds), Bamboo and chick blinds (bamboo-chick-blinds)
- **By need:** Motorised blinds (motorised-blinds)
- **For business:** Commercial (commercial), Architects and builders (trade)
- Link at the foot of the menu: **See every blind** (blinds)

## 2. Footer

| Key | Canada | India |
| --- | --- | --- |
| `footer.brand_line` | Every hour, exactly right. | Every hour, exactly right. |
| `footer.col_products` | Products | Blinds |
| `footer.col_company` | Company | Company |
| `footer.col_help` | Help | Help |
| `footer.col_areas` | Where we work | Where we work |
| `footer.cta` | Arrange a Light Study | Arrange a Light Study |
| `footer.reply_promise` | We reply to every message within one working day. | We reply to every message within one working day. |
| `footer.legal` | © {{YEAR}} {{BUSINESS_NAME_CA}}. All rights reserved. | © {{YEAR}} {{BUSINESS_NAME_IN}}. All rights reserved. |
| `footer.cookie_settings` | Cookie settings | Cookie settings |

- **Company:** About, Reviews, Careers, Commercial, Designers and builders (India: Architects and builders), and Projects once it goes live
- **Help:** Light Study, How it works, Warranty, Safety, Accessibility, Contact
- **Where we work (Canada):** Nova Scotia, New Brunswick, Prince Edward Island, Newfoundland and Labrador, All areas we serve
- **Where we work (India):** Kerala, Tamil Nadu, Karnataka, All places we serve
- **Legal row:** Privacy notice (/privacy/), Terms of use (/terms/), Website accessibility (/accessibility/), Cookie settings
- **Products column:** the same links as the "Shades" and "Blinds" groups of the products menu, with "See every product" at the end.

## 3. Global home: `{{COUNTRY_CHOOSER}}`

| Key | Text |
| --- | --- |
| `chooser.heading` | Where is your home? |
| `chooser.canada` | Canada |
| `chooser.canada_note` | Nova Scotia, New Brunswick, Prince Edward Island, and Newfoundland and Labrador |
| `chooser.india` | India |
| `chooser.india_note` | Kerala, Tamil Nadu and Karnataka |
| `chooser.us` | United States |
| `chooser.uk` | United Kingdom |
| `chooser.soon` | Coming soon |
| `chooser.remember` | We'll remember your choice on this device. |

The United States and United Kingdom are shown, not linked, until those stages launch.

## 4. Components on the pages

### `{{CTA_BOOK}}` (710 pages)

| Key | Canada | India |
| --- | --- | --- |
| `cta_book.heading` | See your windows at their hardest hour | See your windows at their hardest hour |
| `cta_book.body` | A design consultant visits at the hour that matters, measures every window and holds fabrics to your light. You receive a written Light Plan. There's no charge for the Light Study, and nothing is made until you approve your plan. | A design consultant visits at the hour that matters, measures every window and holds fabrics to your light. You receive a written Light Plan. There's no charge for the Light Study, and nothing is made until you approve your plan. |
| `cta_book.button` | Arrange a Light Study | Arrange a Light Study |
| `cta_book.secondary` | Call {{PHONE_CA}} | Message the studio |
| `cta_book.small` | Most visits take an hour to an hour and a half. | Most visits take an hour to an hour and a half. Family abroad can join by video call. |

On blog posts, use the shorter version:

| Key | Text |
| --- | --- |
| `cta_book.blog_heading` | Plan it in your own light |
| `cta_book.blog_body` | A Light Study brings this advice to your windows, at the hour that matters most. There's no charge for the visit. |
| `cta_book.blog_button` | Arrange a Light Study |

On location pages, the heading can name the place: `cta_book.place_heading` = "Arrange a Light Study in {place}".

### `{{TRUST_STRIP}}` (510 pages)

Four short facts, shown in this order:

1. No charge for the Light Study
2. Our own team fits every blind
3. Five-year limited warranty
4. Fitted two to three weeks after you approve your plan

Optional fifth item, shown only once the owner confirms the founding year: **Family-run since 1980**.

On Newfoundland and Labrador and island pages, item 4 reads: "Fitted two to three weeks after you approve your plan, plus shipping time".

### `{{FORM_SHORT}}` (598 pages)

See section 5, form A.

### `{{AREA_CHECKER}}` (Canada and India home, Light Study and Areas pages)

| Key | Canada | India |
| --- | --- | --- |
| `area.heading` | Do we visit your area? | Do we visit your area? |
| `area.label` | Your postal code or town | Your PIN code or town |
| `area.placeholder` | For example, B3H or Wolfville | For example, 682020 or Thrissur |
| `area.button` | Check | Check |
| `area.yes` | Yes, we visit {place}. | Yes, we visit {place}. |
| `area.yes_link` | See {place} | See {place} |
| `area.arrange` | We visit {place} on planned days. We'll agree a date with you when you get in touch. | We visit {place} on planned days. We'll agree a date with you when you get in touch. |
| `area.ferry` | We plan visits to {place} around the ferry or flights and confirm a firm date with you. | (not used) |
| `area.not_found` | We couldn't match that. Try your town's name, or tell us where you are and we'll let you know. | We couldn't match that. Try your town's name, or tell us where you are and we'll let you know. |
| `area.not_yet` | We don't visit {place} yet. Leave your details and we'll tell you as soon as we do. | We don't visit {place} yet. Leave your details and we'll tell you as soon as we do. |

The checker matches against the town list in each location page's "Areas we serve" section and must never show a search-only locality.

### `{{MAP}}` (508 location pages)

| Key | Text |
| --- | --- |
| `map.caption` | The area we visit around {place}. Our consultants come to you. |
| `map.alt` | Map of {place} and the surrounding communities we visit |
| `map.fallback` | Map unavailable. See the list of places we serve above. |

The map shows a service area, never a pin that suggests an office in that town.

### `{{PROOF_REVIEWS}}` (516 pages)

| Key | Text |
| --- | --- |
| `reviews.heading` | What customers say |
| `reviews.source` | From {source}, shown as written |
| `reviews.more` | Read more reviews |

Hidden entirely when there are no real reviews to show. No star averages or counts in schema for our own reviews.

### `{{PROOF_PROJECTS}}` (72 pages)

| Key | Text |
| --- | --- |
| `projects.heading` | Recent projects |
| `projects.more` | See all projects |
| `projects.card_meta` | {place} · {product} |

Hidden when there are no published projects.

### `{{PROJECT_FILTERS}}` (projects pages)

The page token is `{{PROJECT_FILTERS place room product}}`: three filters, by place, room and product. The values come from the published project records.

| Key | Canada | India |
| --- | --- | --- |
| `filters.label` | Show projects | Show projects |
| `filters.place` | Town | City or town |
| `filters.place_all` | All towns | All places |
| `filters.room` | Room | Room |
| `filters.room_all` | All rooms | All rooms |
| `filters.product` | Product | Blind |
| `filters.product_all` | All products | All blinds |
| `filters.clear` | Clear filters | Clear filters |
| `filters.count` | {n} projects | {n} projects |
| `filters.empty` | No projects match these choices yet. | No projects match these choices yet. |

### `{{CTA_REVIEW_LINK}}` (projects pages)

| Key | Text |
| --- | --- |
| `review_link.heading` | Had us in your home? |
| `review_link.body` | We'd be grateful for a review once you've lived with your blinds for a few weeks. |
| `review_link.button` | Leave a review |

### `{{FEATURED_POST}}` and `{{POST_LIST}}` (blog home and topic pages)

| Key | Text |
| --- | --- |
| `blog.featured` | Featured |
| `blog.latest` | Latest advice |
| `blog.read` | Read the article |
| `blog.minutes` | {n} min read |
| `blog.updated` | Updated {date} |
| `blog.by` | By {author} |
| `blog.reviewed` | Reviewed by {reviewer} |
| `blog.topics` | Topics |
| `blog.all_topics` | All topics |
| `blog.keep_reading` | Keep reading |
| `blog.sources` | Sources |
| `blog.load_more` | Show more articles |

### `{{CTA_WHATSAPP}}` (India, 415 pages)

| Key | Text |
| --- | --- |
| `whatsapp.button` | Message the studio |
| `whatsapp.aria` | Message the LifeSpace studio on WhatsApp |
| `whatsapp.prefill` | Hello LifeSpace, I'd like to arrange a Light Study in {place}. |
| `whatsapp.hours` | We reply within one working day. |

`{place}` is the page's place name; on pages without one, use "Hello LifeSpace, I'd like to arrange a Light Study."

### `{{CTA_CALL}}`

| Key | Canada | India |
| --- | --- | --- |
| `call.button` | Call {{PHONE_CA}} | Call {{PHONE_IN}} |
| `call.hours` | {{HOURS_CA}}, Atlantic Time | {{HOURS_IN}} |

### `{{CTA_SERVICE_REQUEST}}` (warranty pages)

| Key | Text |
| --- | --- |
| `service.heading` | Something not working as it should? |
| `service.body` | Tell us what's happening and, if you can, send a photo. We'll reply within one working day. |
| `service.button` | Request service |

See section 5, form B.

### `{{CTA_TRADE_ACCOUNT}}` (trade pages)

| Key | Canada | India |
| --- | --- | --- |
| `trade.heading` | Work with us on your next project | Work with us on your next project |
| `trade.body` | For interior designers, architects and builders. Tell us about your practice and we'll set up your trade account. | For interior designers, architects and builders. Tell us about your practice and we'll set up your trade account. |
| `trade.button` | Open a trade account | Open a trade account |
| `trade.email` | Or email {{TRADE_EMAIL}} | Or email {{TRADE_EMAIL_IN}} |

See section 5, form C.

### `{{CTA_PROJECT_TEAM}}` (global About page)

| Key | Text |
| --- | --- |
| `project_team.heading` | Planning a larger project? |
| `project_team.body` | Hotels, offices, schools, hospitals and multi-unit buildings work directly with our project team. |
| `project_team.button` | Talk to our project team |

### Image slots

Every `{{IMAGE: description | alt text}}` becomes an image with the alt text given. An empty slot (no photo yet) renders nothing, not a grey box.

### FAQ blocks

| Key | Text |
| --- | --- |
| `faq.expand` | Show answer |
| `faq.collapse` | Hide answer |

Answers are visible in the page source as well as in the FAQPage schema, word for word.

### Breadcrumbs

`breadcrumb.home` = Home. Country homes appear as "Canada" and "India".

## 5. Forms

All forms: required fields are marked "Required"; the send button shows "Sending…" while sending. Every form carries this line under the button: "We use your details only to answer you and plan your project. See our privacy notice." The marketing tick box is optional, unticked by default, and separate from sending the form.

### Form A: Light Study request (`{{FORM_SHORT}}`)

| Field | Label | Help text | Required |
| --- | --- | --- | --- |
| name | Your name | | Yes |
| phone | Phone | Canada: We'll call or text to agree a time. India: WhatsApp number if different. | Yes |
| email | Email | We'll send your Light Plan here. | Yes |
| area | Canada: Town or postal code. India: City, town or PIN code | | Yes |
| windows | Roughly how many windows? | Options: 1 to 5, 6 to 10, 11 to 20, More than 20, Not sure | No |
| rooms | Which rooms? | Open text, for example "bedrooms and the living room" | No |
| special | Anything special? | Tick boxes: Patio or French doors, Skylights, Arched or odd shapes, Very large or tall windows, Windows I can't reach, Balcony or sit-out | No |
| motor | Interested in motorized shades? (India: motorised blinds) | Yes, Maybe, No | No |
| timing | Any deadline? | For example a move-in date, a renovation, a baby on the way | No |
| language | Canada, New Brunswick pages only: Preferred language (English, Français). India: Preferred language: {{OWNER: languages offered}} | | No |
| abroad | India only: I'm arranging this from abroad | When ticked, show: Your country and time zone, and "We can include you by video call." | No |
| photos | Photos of your windows | Optional. Up to 5 photos. | No |
| marketing | Send me occasional ideas and news from LifeSpace. You can stop at any time. | | No |

| Key | Text |
| --- | --- |
| `form_a.heading` | Arrange your Light Study |
| `form_a.intro` | Tell us a little about your home. We'll reply within one working day to agree a time. |
| `form_a.button` | Request a Light Study |
| `form_a.success_heading` | Thank you, {first_name}. |
| `form_a.success_body` | We've received your request and will be in touch within one working day to arrange a time that suits you. |
| `form_a.error` | Something went wrong and your request wasn't sent. Please try again, or call us on {{PHONE_CA}}. (India: or WhatsApp us on {{WHATSAPP_IN}}.) |

Field errors:

| Key | Text |
| --- | --- |
| `err.required` | Please fill this in. |
| `err.email` | Please check your email address. |
| `err.phone` | Please check your phone number, including the area code. (India: including the country code if you're abroad.) |
| `err.postal` | Please check your postal code. (India: Please check your PIN code.) |
| `err.photo_size` | That photo is too large. Please choose one under 10 MB. |
| `err.photo_type` | Please choose a JPG, PNG or HEIC photo. |

### Form B: service request (warranty pages)

Fields: Your name; Phone; Email; Address where the blinds are fitted; Which product and room ("For example, the cellular shade in the main bedroom"); What's happening (text); Photos (optional); Your Light Plan or order reference, if you have it (optional).

| Key | Text |
| --- | --- |
| `form_b.heading` | Request service |
| `form_b.button` | Send service request |
| `form_b.success_heading` | Thank you, {first_name}. |
| `form_b.success_body` | We've received your request and will reply within one working day. If it's covered by your five-year limited warranty, we'll tell you what happens next. |

### Form C: trade account

Fields: Your name; Practice or company; Your role (Interior designer, Architect, Builder or developer, Other); Phone; Email; City; Website or portfolio (optional); Current projects (optional text).

| Key | Text |
| --- | --- |
| `form_c.heading` | Open a trade account |
| `form_c.button` | Send |
| `form_c.success_body` | Thank you. Our trade team will contact you within one working day. |

### Form D: project team (commercial and About pages)

Fields: Your name; Organisation; Project type (Hotel or resort, Office, School or university, Hospital or clinic, Multi-unit residential, Other); Location; Approximate number of windows (optional); Project stage (Design, Under construction, Occupied building); Phone; Email; Message.

| Key | Text |
| --- | --- |
| `form_d.heading` | Tell us about your project |
| `form_d.button` | Send |
| `form_d.success_body` | Thank you. Our project team will reply within one working day. |

## 6. Messages to customers

Sent by email, and in India also by WhatsApp. Canada text messages use the WhatsApp versions, shortened where needed. Sign-off for all emails: "The LifeSpace team" with the country phone number.

### M1. Request received (immediately)

**Subject:** We've received your Light Study request

Hello {first_name},

Thank you for getting in touch. We'll contact you within one working day to arrange a time for your Light Study, ideally at the hour your rooms need the most help.

If it's easier, reply to this email with photos of your windows or a time that suits you.

The LifeSpace team

**WhatsApp:** Hello {first_name}, thank you for your request. We'll be in touch within one working day to arrange your Light Study. The LifeSpace team

### M2. Visit confirmed

**Subject:** Your Light Study on {date} at {time}

Hello {first_name},

Your Light Study is arranged for {date} at {time} at {address}. {consultant_name} will visit, and it usually takes an hour to an hour and a half.

To get the most from the visit:
- leave the blinds or curtains as you normally have them;
- think about the rooms that trouble you most, and when;
- have any plans, photos or ideas you'd like to share to hand.

There's no charge for the Light Study. If you need to change the time, reply to this email or call {{PHONE_CA}} (India: WhatsApp {{WHATSAPP_IN}}).

The LifeSpace team

### M3. Reminder (the day before)

**WhatsApp or text:** Hello {first_name}, a reminder that {consultant_name} will visit for your Light Study tomorrow at {time}. Reply here if you need to change it. The LifeSpace team

### M4. Your Light Plan

**Subject:** Your Light Plan is ready

Hello {first_name},

Your Light Plan is attached. It sets out what we recommend for each window and why, with the fabric, mount, lift and finishing details, the warranty and the timing.

Read it at your own pace. Change anything, ask about anything, or approve some rooms now and others later. Nothing is made until you approve it.

When you're ready, reply to this email or call us.

The LifeSpace team

### M5. Plan approved, fitting date

**Subject:** Your fitting date: {date}

Hello {first_name},

Thank you for approving your Light Plan. Your blinds are being made, and our fitting team will be with you on {date} at {time}.

Before we arrive, please clear a path to the windows, tell us about any alarms or window sensors, and if a hardwired motor is part of your plan, have the electrical work done. Our team will fit everything, test each piece and show you how it all works.

The LifeSpace team

### M6. Fitting reminder (the day before)

**WhatsApp or text:** Hello {first_name}, our fitting team will be with you tomorrow at {time}. Reply here if anything has changed. The LifeSpace team

### M7. After fitting (the next day)

**Subject:** Caring for your new blinds

Hello {first_name},

We hope the first evening with your new blinds was a good one. Your care guide and warranty details are attached. Every LifeSpace blind, shade and shutter comes with our five-year limited warranty.

If anything isn't working as it should, reply to this email and we'll arrange to look at it.

The LifeSpace team

### M8. Review request (three weeks after fitting)

**Subject:** How are your blinds working for you?

Hello {first_name},

You've now lived with your blinds through a few weeks of mornings, afternoons and evenings. If they've made a difference, we'd be grateful if you'd share your experience: {review_link}

If anything could be better, please tell us first by replying to this email, so we can fix it.

The LifeSpace team

Send to every customer, not only those expected to be happy.

### M9. Service request received

**Subject:** We've received your service request

Hello {first_name}, thank you for letting us know. We'll reply within one working day with next steps. The LifeSpace team

## 7. Utility pages (not in the content folder; all noindex)

### 404

- **Heading:** This page isn't here
- **Body:** The page may have moved, or the address may be mistyped. Here are some good places to start.
- **Links:** Arrange a Light Study; Blinds and shades (India: Blinds); Areas we serve; Advice; Contact
- **Country switch:** Looking for Canada or India? Choose your country.

### Thank-you pages (after form A, B, C, D)

Use the matching success heading and body from section 5, then:
- **What happens next:** We'll contact you within one working day. Meanwhile, you might like to read how a Light Study works.
- **Links:** How it works; Advice; Back to the page you were on

### Unsubscribe

- **Heading:** You're unsubscribed
- **Body:** We won't send you any more ideas and news. You'll still hear from us about any project or warranty you have with us.

### Error (server)

- **Heading:** Something went wrong on our side
- **Body:** Please try again in a moment. If it keeps happening, call {{PHONE_CA}} (India: WhatsApp {{WHATSAPP_IN}}).

## 8. Cookie banner and settings

| Key | Text |
| --- | --- |
| `cookies.heading` | Cookies on this site |
| `cookies.body` | We use cookies that are needed for the site to work. With your permission, we'd also like to use cookies that help us understand how the site is used, so we can improve it. |
| `cookies.accept` | Accept all |
| `cookies.necessary` | Necessary only |
| `cookies.choose` | Choose |
| `cookies.link` | Privacy notice |
| `cookies.settings_heading` | Cookie settings |
| `cookies.necessary_title` | Necessary |
| `cookies.necessary_body` | Needed for the site to work, such as remembering your country and your cookie choices. Always on. |
| `cookies.analytics_title` | Analytics |
| `cookies.analytics_body` | Help us understand which pages are useful. Information is grouped and not used to identify you. |
| `cookies.marketing_title` | Marketing |
| `cookies.marketing_body` | Only if we use advertising tools: {{OWNER: tools, or remove this category}} |
| `cookies.save` | Save choices |

Analytics and marketing cookies stay off until the visitor agrees.

## 9. Small labels

| Key | Text |
| --- | --- |
| `label.back_to_top` | Back to top |
| `label.share` | Share |
| `label.copy_link` | Copy link |
| `label.copied` | Link copied |
| `label.open_new_tab` | Opens in a new tab |
| `label.loading` | Loading |
| `label.close` | Close |
| `label.next` | Next |
| `label.previous` | Previous |
| `label.page_of` | Page {n} of {total} |
| `label.phone_link_aria` | Call LifeSpace |
| `label.whatsapp_link_aria` | Message the LifeSpace studio on WhatsApp |
| `label.external` | External link |

Dates: Canada "December 8, 2026"; India "8 December 2026". Times: "10:30 a.m." in both.
