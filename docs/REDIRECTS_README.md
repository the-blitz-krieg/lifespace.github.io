# Redirects for the old lifespaceblinds.com URLs

Nothing from the old website is used in the new one: not its content, not its structure, not its positioning. The only link between the two is this list. Each old URL gets a permanent 301 redirect to the closest page in the new site.

No page in the new site was created to receive a redirect. Every target page exists for its own reason (the owner's product line, the location workbooks, keyword research or the brand plan), shown in the last column of REDIRECTS_301.csv.

## What the file covers

- Source: the 34 URLs in the old site's sitemap, checked on 6 December 2026 and again on 8 December 2026. Nothing had changed: the same 34 URLs, the same paths in the old llms.txt, and the old subpages no longer respond.
- 30 of them get a 301 (REDIRECTS_301.csv).
- The other four keep their addresses: / and /about/ (new pages at the same address), and /llms.txt and /llms-full.txt (replaced by the new versions in build/).
- All 30 target pages are written and in the content folder, including /ca-en/blog/planning-window-coverings-for-a-new-build/ (written 8 December).

## Files

- REDIRECTS_301.csv: the map, one row per old URL, with the reason each target page exists.
- build/_redirects: the same map in the format Cloudflare Pages and Netlify read, with each old URL listed with and without its trailing slash.

## How to serve them

GitHub Pages cannot send a 301 on its own. Choose one of these:

1. Keep the site on GitHub Pages and put Cloudflare in front of it. Load REDIRECTS_301.csv into Cloudflare Bulk Redirects, and add one rule that sends http and the unused host (www or bare domain) to the chosen https host.
2. Host the built site on Cloudflare Pages or Netlify, which read build/_redirects from the site root.

## Rules for the developer

1. One hop only. Never chain one redirect into another.
2. Keep the redirects permanently.
3. Force https and a single host (www or bare domain, choose one) in the same single hop.
4. Submit the new sitemap, and make sure every internal link points at the new URLs.
5. After launch, check Search Console for any other old URL that still gets visits or links, and send it to its closest new page the same way.

## Testing before and after launch

For each old URL, with and without the trailing slash, over http and https and on both hosts: one 301 response, then a 200 on the new page. No 302s, no chains, no loops.

## Deliberately left out

- The 504 URLs on the Redirects sheet of the Atlantic Canada location workbook. They come from an earlier site plan and none of them was on lifespaceblinds.com. Add them only if any of them was ever published.
- Draft URLs from earlier versions of this build. They were never published, so they need no redirect.
