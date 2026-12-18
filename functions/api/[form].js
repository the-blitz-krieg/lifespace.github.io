// Form endpoint for the LifeSpace site: POST /api/light-study, /api/service-request, /api/trade-account, /api/project-team.
//
// What it does, in order:
//   1. Accepts POST only, from this site only (Origin or Referer must match), in the two form encodings browsers use.
//   2. Rejects oversized bodies before reading them, and counts fields and files.
//   3. Drops bots quietly: a filled honeypot field, or a form sent too fast when Turnstile is not configured.
//   4. Verifies Cloudflare Turnstile when TURNSTILE_SECRET is set.
//   5. Validates every field against functions-lib/forms.js, which the build reads from the real forms:
//      known fields only, required fields present, maximum lengths, allowed options, email, phone and URL formats.
//   6. Checks each photo's file signature (never the file name), attaches the photos to the request email (free, no storage needed),
//      and also stores them in the private R2 bucket when the optional LEADS binding exists.
//   7. Saves the request as JSON in the same bucket and sends it to FORM_WEBHOOK_URL, signed with FORM_WEBHOOK_SECRET.
//   8. Answers JSON to the page script, or a 303 redirect to the thank-you page when the browser posted the form itself.
// Nothing the visitor typed is ever written back into a response, so nothing can be reflected into a page.
//
// Environment (Cloudflare Pages > Settings > Variables and Secrets / Bindings):
//   LEADS               R2 bucket binding (private, no public access)          recommended
//   FORM_WEBHOOK_URL    https URL that receives each request as JSON            recommended
//   FORM_WEBHOOK_URL_CA, FORM_WEBHOOK_URL_IN   optional: send each country's requests to its own inbox or CRM
//   FORM_WEBHOOK_SECRET HMAC key; the receiver checks X-LifeSpace-Signature     required when FORM_WEBHOOK_URL is set
//   TURNSTILE_SECRET    Turnstile secret key (the site key is public, in build/site-data.yml)
//   ALLOWED_ORIGINS     extra origins allowed to post, comma separated (for example a staging address)
//   FORM_EMAIL_TO       inbox that gets each request by email (hello@lifespaceblinds.com), sent with Cloudflare Email Service
//   FORM_EMAIL_FROM     sender on the onboarded sending domain, for example forms@mail.lifespaceblinds.com
//   CF_ACCOUNT_ID, CF_EMAIL_TOKEN   account id and an API token limited to Email Sending (type Secret)
// At least one of LEADS, FORM_WEBHOOK_URL or the email settings must be set, or every submission is refused rather than lost.

import { SECURITY_HEADERS } from '../../functions-lib/headers.js';
import { FORMS, MARKETING_WORDING } from '../../functions-lib/forms.js';

const MB = 1024 * 1024;
const MAX_BODY = 40 * MB;        // five photos of up to 10 MB would exceed this; the page script checks the total too
const MAX_PHOTO = 10 * MB;
const MAX_PHOTOS = 5;
const MAX_ATTACH = 17 * MB;     // photos attached to one email; base64 makes it about 23 MB, under the 25 MiB limit for a verified inbox
const MAX_ENTRIES = 80;
const MIN_FILL_MS = 3000;
const THANKS = {
  'light-study': 'thank-you/',
  'service-request': 'service-request-received/',
  'trade-account': 'thank-you/',
  'project-team': 'thank-you/',
};
const COUNTRY_BASE = { ca: '/ca-en/', in: '/in-en/' };
const HIDDEN = {
  form: (v) => /^[a-d]$/.test(v),
  country: (v) => v === 'ca' || v === 'in',
  page: (v) => v.length <= 200 && /^\/(?:[a-z0-9-]+\/)*$/.test(v),
  place: (v) => v.length <= 80,
  utm: (v) => v.length <= 300,
  referrer: (v) => v.length <= 200,
  started: (v) => /^\d{10,13}$/.test(v),
};

// ------------------------------------------------------------------ responses
function headers(extra = {}) {
  const h = new Headers(SECURITY_HEADERS);
  h.set('Cache-Control', 'no-store');
  for (const [k, v] of Object.entries(extra)) h.set(k, v);
  return h;
}

function wantsJson(request) {
  return (request.headers.get('Accept') || '').includes('application/json');
}

const MESSAGES = {
  400: 'Some of the details could not be read. Please go back, check the form and try again.',
  404: 'There is no form at this address.',
  403: 'This form can only be sent from the LifeSpace website.',
  405: 'This address only accepts forms sent from the LifeSpace website.',
  413: 'The photos were too large to send together. Please go back and choose fewer or smaller photos.',
  415: 'This form could not be read. Please go back and try again.',
  502: 'Your request could not be delivered. Please try again in a few minutes, or call us.',
  503: 'Requests cannot be received right now. Please try again later, or call us.',
};

function fail(request, status, code) {
  if (wantsJson(request)) {
    return new Response(JSON.stringify({ ok: false, error: code }), { status, headers: headers({ 'Content-Type': 'application/json; charset=utf-8' }) });
  }
  // A fixed page: no visitor input is included, so nothing can be reflected.
  const html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    + '<meta name="robots" content="noindex"><title>Request not sent | LifeSpace Blinds</title></head><body><main>'
    + '<h1>Your request wasn\u2019t sent</h1><p>' + (MESSAGES[status] || MESSAGES[400]) + '</p>'
    + '<p><a href="/">Go to the LifeSpace home page</a></p></main></body></html>';
  return new Response(html, { status, headers: headers({ 'Content-Type': 'text/html; charset=utf-8' }) });
}

function done(request, form, country) {
  if (wantsJson(request)) {
    return new Response(JSON.stringify({ ok: true }), { status: 200, headers: headers({ 'Content-Type': 'application/json; charset=utf-8' }) });
  }
  const base = COUNTRY_BASE[country] || COUNTRY_BASE.ca;
  return new Response(null, { status: 303, headers: headers({ Location: base + THANKS[form] }) });
}

// ------------------------------------------------------------------ request checks
function sameSite(request, env) {
  const self = new URL(request.url).origin;
  const allowed = new Set([self, ...String(env.ALLOWED_ORIGINS || '').split(',').map((s) => s.trim()).filter(Boolean)]);
  const site = request.headers.get('Sec-Fetch-Site');
  if (site && site !== 'same-origin') return false;
  const origin = request.headers.get('Origin');
  if (origin) return allowed.has(origin);
  const ref = request.headers.get('Referer');
  if (!ref) return false;
  try {
    return allowed.has(new URL(ref).origin);
  } catch {
    return false;
  }
}

// Text from the visitor: control characters removed, line breaks kept only where the field is multi-line.
function tidy(value, multiline) {
  let v = String(value).normalize('NFC').replace(/\r\n?/g, '\n');
  v = v.replace(multiline ? /[\u0000-\u0008\u000B-\u001F\u007F-\u009F\u2028\u2029\u202A-\u202E\u2066-\u2069]/g
                          : /[\u0000-\u001F\u007F-\u009F\u2028\u2029\u202A-\u202E\u2066-\u2069]/g, ' ');
  if (multiline) v = v.replace(/\n{3,}/g, '\n\n');
  return v.replace(/[ \t]{2,}/g, ' ').trim();
}

const EMAIL = /^[^\s@<>()[\]\\,;:"]{1,64}@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\.[A-Za-z]{2,24}$/;

function checkValue(type, v) {
  if (type === 'email') return EMAIL.test(v);
  if (type === 'tel') {
    const digits = v.replace(/\D/g, '');
    return /^[0-9+()\-.\s]+$/.test(v) && digits.length >= 10 && digits.length <= 15;
  }
  if (type === 'url') {
    try {
      const u = new URL(/^https?:\/\//i.test(v) ? v : 'https://' + v);
      return (u.protocol === 'https:' || u.protocol === 'http:') && /^[a-z0-9.-]+\.[a-z]{2,}$/i.test(u.hostname) && !u.username && !u.password;
    } catch {
      return false;
    }
  }
  return true;
}

// File type from the first bytes of the file, never from its name or the browser's claim.
function imageKind(b) {
  if (b.length >= 3 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return ['jpg', 'image/jpeg'];
  if (b.length >= 8 && [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a].every((x, i) => b[i] === x)) return ['png', 'image/png'];
  if (b.length >= 12 && String.fromCharCode(b[4], b[5], b[6], b[7]) === 'ftyp') {
    const brand = String.fromCharCode(b[8], b[9], b[10], b[11]);
    if (['heic', 'heix', 'heim', 'heis', 'hevc', 'hevx'].includes(brand)) return ['heic', 'image/heic'];
    if (['mif1', 'msf1'].includes(brand)) return ['heif', 'image/heif'];
  }
  return null;
}

function toBase64(bytes) {
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

async function hmacHex(secret, body) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(body));
  return [...new Uint8Array(sig)].map((x) => x.toString(16).padStart(2, '0')).join('');
}

function allowedHosts(env, host) {
  const hosts = new Set([host]);
  for (const o of String(env.ALLOWED_ORIGINS || '').split(',')) {
    try {
      hosts.add(new URL(o.trim()).hostname);
    } catch {
      // ignore anything that is not a full origin
    }
  }
  return hosts;
}

async function turnstileOk(env, token, ip, host) {
  if (!token || token.length > 2048) return false;
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET);
  body.append('response', token);
  if (ip) body.append('remoteip', ip);
  body.append('idempotency_key', crypto.randomUUID());
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body, signal: AbortSignal.timeout(8000) });
    const j = await r.json();
    return j.success === true && (!j.hostname || allowedHosts(env, host).has(j.hostname));
  } catch {
    return false;
  }
}

// ------------------------------------------------------------------ handler
export async function onRequest(context) {
  const { request, env, params } = context;
  const form = String(params.form || '');
  const rules = FORMS['/api/' + form];
  if (!rules || !THANKS[form]) return fail(request, 404, 'not_found');
  if (request.method !== 'POST') {
    const r = fail(request, 405, 'method');
    r.headers.set('Allow', 'POST');
    return r;
  }
  if (!sameSite(request, env)) return fail(request, 403, 'origin');

  const type = (request.headers.get('Content-Type') || '').toLowerCase();
  if (!type.startsWith('multipart/form-data') && !type.startsWith('application/x-www-form-urlencoded')) return fail(request, 415, 'type');
  const length = Number(request.headers.get('Content-Length') || '0');
  if (!Number.isFinite(length) || length > MAX_BODY) return fail(request, 413, 'too_large');
  const hooks = [env.FORM_WEBHOOK_URL, env.FORM_WEBHOOK_URL_CA, env.FORM_WEBHOOK_URL_IN].filter(Boolean);
  const mail = Boolean(env.FORM_EMAIL_TO && env.FORM_EMAIL_FROM && env.CF_ACCOUNT_ID && env.CF_EMAIL_TOKEN);
  if (!env.LEADS && !hooks.length && !mail) return fail(request, 503, 'not_configured');
  if (hooks.some((h) => !/^https:\/\//.test(h)) || (hooks.length && !env.FORM_WEBHOOK_SECRET)) return fail(request, 503, 'not_configured');

  let data;
  try {
    data = await request.formData();
  } catch {
    return fail(request, 400, 'unreadable');
  }
  let entries = 0;
  for (const _ of data.keys()) {
    entries += 1;
    if (entries > MAX_ENTRIES) return fail(request, 400, 'too_many_fields');
  }

  const one = (name) => {
    const v = data.get(name);
    return typeof v === 'string' ? v : '';
  };
  const country = HIDDEN.country(one('country')) ? one('country') : 'ca';

  // Bots: answer as if all went well, and keep nothing.
  if (one('website').trim()) return done(request, form, country);
  const started = one('started');
  if (!env.TURNSTILE_SECRET && HIDDEN.started(started) && Date.now() - Number(started) < MIN_FILL_MS) return done(request, form, country);

  const host = new URL(request.url).hostname;
  if (env.TURNSTILE_SECRET) {
    const ok = await turnstileOk(env, one('cf-turnstile-response'), request.headers.get('CF-Connecting-IP'), host);
    if (!ok) return fail(request, 403, 'challenge');
  }

  // Fields: only those the form really has, each checked against its rule.
  const fields = {};
  for (const [name, rule] of Object.entries(rules)) {
    if (name === 'website' || name === 'photos' || rule.type === 'hidden') continue;
    if (rule.type === 'checkbox' && rule.options.length > 1) {
      const picked = [...new Set(data.getAll(name).filter((x) => typeof x === 'string'))];
      if (picked.length > rule.options.length || picked.some((x) => !rule.options.includes(x))) return fail(request, 400, 'invalid_' + name);
      if (rule.required && !picked.length) return fail(request, 400, 'missing_' + name);
      if (picked.length) fields[name] = picked;
      continue;
    }
    const all = data.getAll(name);
    if (all.length > 1 || all.some((x) => typeof x !== 'string')) return fail(request, 400, 'invalid_' + name);
    const v = tidy(all[0] || '', rule.type === 'textarea');
    if (!v) {
      if (rule.required) return fail(request, 400, 'missing_' + name);
      continue;
    }
    if (rule.options.length && !rule.options.includes(v)) return fail(request, 400, 'invalid_' + name);
    if (!rule.options.length && v.length > (rule.max || 200)) return fail(request, 400, 'too_long_' + name);
    if (!checkValue(rule.type, v)) return fail(request, 400, 'invalid_' + name);
    fields[name] = v;
  }
  const meta = {};
  for (const [name, ok] of Object.entries(HIDDEN)) {
    const v = tidy(one(name), false);
    if (v && ok(v)) meta[name] = v;
  }

  // Photos: count, size and real file type; stored privately with a random name.
  const id = crypto.randomUUID();
  const now = new Date();
  const month = now.toISOString().slice(0, 7).replace('-', '/');
  const photos = [];
  let dropped = 0;
  const attachments = [];
  let attachedBytes = 0;
  if (rules.photos) {
    const files = data.getAll('photos').filter((f) => typeof f === 'object' && f && typeof f.arrayBuffer === 'function' && f.size > 0);
    if (files.length > MAX_PHOTOS) return fail(request, 400, 'too_many_photos');
    for (const f of files) {
      if (f.size > MAX_PHOTO) return fail(request, 413, 'photo_too_large');
      const bytes = new Uint8Array(await f.arrayBuffer());
      const kind = imageKind(bytes.subarray(0, 16));
      if (!kind) return fail(request, 400, 'photo_type');
      const n = photos.length + dropped + 1;
      const fname = `${id}-photo-${n}.${kind[0]}`;
      if (attachedBytes + bytes.length <= MAX_ATTACH) {
        attachments.push({ content: toBase64(bytes), filename: fname, type: kind[1], disposition: 'attachment' });
        attachedBytes += bytes.length;
      }
      if (!env.LEADS) {
        dropped += 1;
        continue;
      }
      const key = `photos/${month}/${fname}`;
      await env.LEADS.put(key, bytes, { httpMetadata: { contentType: kind[1], contentDisposition: 'attachment' } });
      photos.push(key);
    }
  }

  const cf = request.cf || {};
  const record = {
    id,
    form,
    received_at: now.toISOString(),
    country,
    page: meta.page || '',
    place: meta.place || '',
    fields,
    photos,
    photos_not_stored: dropped,
    consent: fields.marketing === 'yes'
      ? { marketing: true, wording: MARKETING_WORDING, page: meta.page || '', at: now.toISOString() }
      : { marketing: false },
    source: { utm: meta.utm || '', referrer: meta.referrer || '' },
    visitor_region: { country: typeof cf.country === 'string' ? cf.country : '', region: typeof cf.regionCode === 'string' ? cf.regionCode : '' },
  };
  const body = JSON.stringify(record);

  let saved = false;
  if (env.LEADS) {
    try {
      await env.LEADS.put(`requests/${month}/${id}.json`, body, { httpMetadata: { contentType: 'application/json' } });
      saved = true;
    } catch {
      saved = false;
    }
  }
  let sent = false;
  const hook = env['FORM_WEBHOOK_URL_' + country.toUpperCase()] || env.FORM_WEBHOOK_URL;
  if (hook) {
    try {
      const r = await fetch(hook, {
        method: 'POST',
        body,
        headers: {
          'Content-Type': 'application/json',
          'X-LifeSpace-Request-Id': id,
          'X-LifeSpace-Signature': 'sha256=' + (await hmacHex(env.FORM_WEBHOOK_SECRET, body)),
        },
        redirect: 'error',
        signal: AbortSignal.timeout(10000),
      });
      sent = r.ok;
    } catch {
      sent = false;
    }
  }
  let emailed = false;
  if (mail) {
    const lines = Object.entries(fields).map(([k, v]) => `${k.replace(/_/g, ' ')}: ${Array.isArray(v) ? v.join(', ') : v}`);
    const text = [`New ${form.replace(/-/g, ' ')} request (${country === 'in' ? 'India' : 'Canada'})`, '', ...lines, '',
      `Page: ${record.page}`, `Photos: ${photos.length + dropped} received, ${attachments.length} attached to this email${photos.length ? ' (also in the R2 bucket)' : ''}${photos.length + dropped > attachments.length ? '. Some photos were too large to attach; ask the client to send them by WhatsApp or email.' : ''}`,
      `Marketing consent: ${record.consent.marketing ? 'yes' : 'no'}`, `Received: ${record.received_at}`, `Request id: ${id}`].join('\n');
    const name = String(fields.name || '').slice(0, 80);
    const body2 = { to: env.FORM_EMAIL_TO, from: env.FORM_EMAIL_FROM, subject: `LifeSpace ${country === 'in' ? 'India' : 'Canada'}: ${form.replace(/-/g, ' ')} from ${name}`, text };
    if (attachments.length) body2.attachments = attachments;
    if (fields.email) body2.headers = { 'Reply-To': fields.email };
    try {
      const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${encodeURIComponent(env.CF_ACCOUNT_ID)}/email/sending/send`, {
        method: 'POST', body: JSON.stringify(body2), redirect: 'error', signal: AbortSignal.timeout(20000),
        headers: { Authorization: `Bearer ${env.CF_EMAIL_TOKEN}`, 'Content-Type': 'application/json' },
      });
      const j = await r.json().catch(() => ({}));
      emailed = r.ok && j.success === true;
    } catch {
      emailed = false;
    }
  }
  console.log(JSON.stringify({ form, id, saved, sent, emailed, photos: photos.length + dropped, attached: attachments.length }));
  if (!saved && !sent && !emailed) return fail(request, 502, 'delivery');
  return done(request, form, country);
}
