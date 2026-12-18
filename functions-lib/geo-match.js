// Finds the LifeSpace page for a visitor's city, from the location Cloudflare attaches to each request.
// normPlace() must stay identical to norm_place() in sitegen/sg_main.py, which builds the keys in geo.js.
import { GEO, PAGES } from './geo.js';

export function normPlace(name) {
  return String(name)
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[\u2019'.]/g, '')
    .replace(/[-\u2013,/()]/g, ' ')
    .replace(/\bsaint\b/g, 'st')
    .replace(/\bsainte\b/g, 'ste')
    .replace(/\s+/g, ' ')
    .trim();
}

const COUNTRY_OF = { ca: 'CA', in: 'IN' };

// Returns [url, name] or null. Only answers for the country of the page being viewed and for a city in a
// region LifeSpace serves, so a Windsor in Ontario never matches Windsor in Nova Scotia.
export function localPage(cc, country, region, city) {
  if (COUNTRY_OF[cc] !== country || !region || !city) return null;
  const regions = GEO[cc];
  if (!regions || !Object.prototype.hasOwnProperty.call(regions, region)) return null;
  const keys = regions[region];
  const key = normPlace(city);
  if (!key || key.length > 80 || !Object.prototype.hasOwnProperty.call(keys, key)) return null;
  const hit = PAGES[cc][keys[key]];
  return Array.isArray(hit) ? hit : null;
}
