// Runs only where public/_routes.json sends requests to Functions: the forms (/api/*) and the two country homes.
// On a country home it adds the visitor's country, region and nearest LifeSpace page as data attributes on <html>.
// The page script turns them into a "Near Halifax? See blinds and shades in Halifax" line. Nobody is redirected.
import { SECURITY_HEADERS } from '../functions-lib/headers.js';
import { localPage } from '../functions-lib/geo-match.js';

const HOMES = { '/ca-en/': 'ca', '/in-en/': 'in' };

function clean(value, pattern) {
  const v = typeof value === 'string' ? value.trim().toUpperCase() : '';
  return pattern.test(v) ? v : '';
}

export async function onRequest(context) {
  const { request, next } = context;
  const url = new URL(request.url);
  const cc = HOMES[url.pathname];
  if (!cc) return next();

  const res = await next();
  const type = res.headers.get('content-type') || '';
  if (request.method !== 'GET' || res.status !== 200 || !type.startsWith('text/html')) return res;

  const cf = request.cf || {};
  const country = clean(cf.country, /^[A-Z]{2}$/);
  const region = clean(cf.regionCode, /^[A-Z0-9]{1,3}$/);
  const city = typeof cf.city === 'string' ? cf.city.slice(0, 80) : '';
  const hit = localPage(cc, country, region, city);

  const rewritten = new HTMLRewriter().on('html', {
    element(el) {
      // setAttribute escapes values; country and region are validated above and the page data comes from our own build.
      if (country) el.setAttribute('data-geo-country', country);
      if (region) el.setAttribute('data-geo-region', region);
      if (hit) {
        el.setAttribute('data-local-url', hit[0]);
        el.setAttribute('data-local-name', hit[1]);
      }
    },
  }).transform(res);

  const headers = new Headers(rewritten.headers);
  for (const [k, v] of Object.entries(SECURITY_HEADERS)) headers.set(k, v);
  headers.delete('ETag');
  headers.delete('Access-Control-Allow-Origin');
  headers.delete('Content-Length');
  headers.set('Cache-Control', 'private, max-age=0, must-revalidate');
  return new Response(rewritten.body, { status: rewritten.status, statusText: rewritten.statusText, headers });
}
