# LifeSpace Blinds website content (stage 1)

One Markdown file per page. The folder path is the page's URL: `ca-en/ns/halifax/index.md` is `https://lifespaceblinds.com/ca-en/ns/halifax/`.

The full instructions for building the site are in `build/DEVELOPER_HANDOFF.md`, and every word outside these pages (menus, buttons, forms, messages, utility pages, cookie banner) is in `build/ui-copy.md`. This note is the short version.

## Header block (frontmatter)

Every file starts with a header block between `---` lines:

- `url`, `type`, `locale`: where the page lives and what kind it is.
- `title`, `meta_description`: write these into the page's title tag and meta description exactly as given. Never add anything to the title.
- `h1`: the main heading. The body starts with the same heading as a `# ` line, so render it once.
- `primary_keyword`, `secondary_keywords`: the search terms this page owns. Not shown on the page.
- `breadcrumb`, `parent`, `children`, `related`: navigation data, matching the location spreadsheets.
- `hreflang`: equivalent pages in the other country, and the x-default page.
- `schema`: structured data types to output for the page. Never any price, offer or rating properties.
- `category`, `author`, `reviewed_by`, `published`, `updated`, `reading_time`: blog post details.
- `wave`: the batch the page was written in (1 to 3). Not shown on the page.
- `confirm`: facts the owner must confirm before publishing (timings, terms, coverage, product details). Not shown on the page.
- `index: false`: keep the page noindex and out of the menus until the condition in `index_note` is met.

## Components

Lines in double curly braces are components the build renders, some with attributes: `{{CTA_BOOK}}`, `{{CTA_WHATSAPP}}`, `{{FORM_SHORT}}`, `{{TRUST_STRIP}}`, `{{PROOF_REVIEWS place="Halifax" max=3}}`, `{{PROOF_PROJECTS}}`, `{{MAP place="Halifax"}}`, `{{AREA_CHECKER}}`, `{{COUNTRY_CHOOSER}}`, `{{POST_LIST}}` and others. Proof components hide themselves when there is nothing real to show. `{{IMAGE: what the photo shows | alt text}}` marks a photo slot.

## Placeholders

Values in double curly braces with capital letters, such as `{{PHONE_CA}}` or `{{WHATSAPP_IN}}`, come from `build/site-data.yml`. Notes such as `{{OWNER: ...}}`, `{{AUTHOR: ...}}` and `{{REVIEWER: ...}}` are answered by the owner and written into the page. Nothing in double curly braces may reach a live page unrendered.

## FAQs

Each page's FAQ section is an H2 whose text contains "Questions" or "FAQ", with `###` headings for the questions. Output them as visible text and as FAQPage schema with identical wording.

## Rules

No em dashes or en dashes anywhere. No prices anywhere. No invented reviews, ratings, addresses or figures. Location pages never imply an office in a town unless one exists.
