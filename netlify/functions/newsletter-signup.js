// Newsletter signup for strbooster.com (home, /playbook, /skills).
//
// The site's own form posts here; this function forwards the signup to a
// HighLevel workflow's Inbound Webhook, so the webhook URL never appears in
// the page source and bots can't post to it directly.
//
// Optional Netlify environment variable (a built-in fallback is below):
//   GHL_SIGNUP_WEBHOOK_URL  the URL from the "Inbound Webhook" trigger of the
//                           HighLevel workflow "Newsletter welcome".
// IMPORTANT: an Inbound Webhook trigger does not create a contact by itself. The
// workflow needs a "Create Contact" (or "Create or Update Contact") action right after
// the trigger that maps {{inboundWebhookRequest.email}} and
// {{inboundWebhookRequest.first_name}}, and adds the tags. Without it every run shows
// in the execution log with no name and nothing lands in Contacts (Dec 2026).
const https = require('https');
const TAGS = 'str-booster-brief,free-playbook';
// Answers to "How many homes do you manage?". Anything else is sent on as blank. From 10 homes
// up, the signup also carries the tag "portfolio-review" and homes_10_plus "yes", so the
// workflow can put the contact on David's to-do list. The workflow has to add that step itself.
const HOMES = ['None yet', '1', '2 to 4', '5 to 9', '10 to 24', '25 or more'];
const PORTFOLIO = ['10 to 24', '25 or more'];

// POST JSON with Node's https module, so it works on every Netlify Node runtime
// (global fetch and AbortSignal.timeout are missing on older ones).
function postJson(url, payload, timeoutMs = 10000) {
  return new Promise((resolve, reject) => {
    const body = JSON.stringify(payload);
    const req = https.request(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(body) } }, (res) => {
      let text = '';
      res.on('data', (c) => { if (text.length < 500) text += c; });
      res.on('end', () => resolve({ status: res.statusCode, text: text.slice(0, 300) }));
    });
    req.setTimeout(timeoutMs, () => req.destroy(new Error('timed out after ' + timeoutMs + 'ms')));
    req.on('error', reject);
    req.end(body);
  });
}

// Field names follow HighLevel's own contact fields (first_name, name, email) so the
// workflow's "Create Contact" action can map them straight from the webhook data.
// `source` says where the visitor came from, for the contact's "Contact source" field, e.g.
// "instagram / dm / pack (strbooster.com/playbook)", "www.google.com (strbooster.com/)" or
// "direct (strbooster.com/)". The workflow's Create Contact action has to map it.
const payloadFor = (firstName, email, page, attribution, homes) => ({
  first_name: firstName,
  name: firstName,
  full_name: firstName,
  email,
  tags: PORTFOLIO.includes(homes) ? TAGS + ',portfolio-review' : TAGS,
  homes,
  homes_10_plus: PORTFOLIO.includes(homes) ? 'yes' : 'no',
  source: sourceLabel(attribution) + ' (strbooster.com' + (page || '/') + ')',
  page: page || '/',
  signed_up_at: new Date().toISOString(),
  ...attribution,
});

const clean = (value, max) =>
  typeof value === 'string' ? value.replace(/[\u0000-\u001f\u007f]/g, '').trim().slice(0, max) : '';

// Campaign tags and referrer from app.js, cleaned the same way as 52rev-interest.js.
function attributionFrom(raw) {
  const incoming = raw && typeof raw === 'object' ? raw : {};
  const attribution = {};
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']) {
    attribution[key] = clean(incoming[key], 150);
  }
  attribution.landing_page = '';
  try {
    const url = new URL(incoming.landing_page);
    if (['https:', 'http:'].includes(url.protocol) && SITE_HOSTS.includes(url.hostname)) {
      attribution.landing_page = (url.origin + url.pathname).slice(0, 500);
    }
  } catch {}
  attribution.referring_host = /^[a-z0-9.-]{1,253}$/i.test(incoming.referring_host || '') ? String(incoming.referring_host) : '';
  return attribution;
}
function sourceLabel(a) {
  if (a.utm_source) return [a.utm_source, a.utm_medium, a.utm_campaign].filter(Boolean).join(' / ');
  return a.referring_host && !SITE_HOSTS.includes(a.referring_host) ? a.referring_host : 'direct';
}

function parse(event) {
  const raw = event.isBase64Encoded ? Buffer.from(event.body || '', 'base64').toString('utf8') : event.body || '';
  if (!raw || raw.length > 8192) return null;
  const type = String((event.headers && (event.headers['content-type'] || event.headers['Content-Type'])) || '');
  if (type.includes('application/json')) {
    try { return JSON.parse(raw); } catch { return null; }
  }
  return Object.fromEntries(new URLSearchParams(raw));
}

// The HighLevel "Newsletter welcome" workflow's Inbound Webhook. The Netlify variable
// GHL_SIGNUP_WEBHOOK_URL wins when it is set; this built-in address is the fallback,
// added Dec 2026 because the variable did not reach the live function. The repo is
// public, so anyone could post to this address: if junk contacts ever appear, make a
// new Inbound Webhook in HighLevel and replace the address here.
const DEFAULT_WEBHOOK = 'https://services.leadconnectorhq.com/hooks/VYmmcd3zhhauMLyqAUSb/webhook-trigger/ef963524-6a67-4d4a-a11f-b2a5dfc4bc2d';
// Trimmed, because a pasted value often carries a stray space or line break.
const webhookUrl = () => String(process.env.GHL_SIGNUP_WEBHOOK_URL || DEFAULT_WEBHOOK).trim();

// Bot filtering, the same checks as 52rev-interest.js. Submissions that fail get the
// normal success reply (so bots don't learn what to change) but are not sent to HighLevel:
//   - the hidden "sb_trap" field (a honeypot real visitors never see) is filled
//   - the form was sent less than 3 seconds after it appeared (signup.js sends elapsed_ms;
//     a post without it, from a script or with JavaScript off, is treated as a bot)
//   - the request didn't come from a strbooster.com page
//   - the name is one long random-looking word (e.g. "QoiDkKpbDIqumWQVpAbJc")
//   - the address is a Gmail address padded with dots (e.g. s.m.a.rq.uez7@gmail.com)
//   - the same visitor sent more than 3 signups in 10 minutes
const SITE_HOSTS = ['strbooster.com', 'www.strbooster.com'];
const MIN_FILL_MS = 3000;
const header = (event, name) => {
  const h = event.headers || {};
  return String(h[name] || h[name.toLowerCase()] || '');
};
function fromSite(event) {
  const source = header(event, 'origin') || header(event, 'referer');
  try { return SITE_HOSTS.includes(new URL(source).hostname); } catch { return false; }
}
function randomLookingName(name) {
  if (!/^[A-Za-z]{12,}$/.test(name)) return false;
  return (name.slice(1).match(/[A-Z]/g) || []).length >= 3;
}
function dotPaddedGmail(email) {
  const [local, domain] = email.split('@');
  if (!['gmail.com', 'googlemail.com'].includes(domain)) return false;
  return (local.match(/\./g) || []).length >= 3;
}
// Per-instance memory only (it resets when Netlify starts a new instance), so it slows
// a burst from one address rather than blocking it for good.
const recent = new Map();
function tooMany(event) {
  const ip = header(event, 'x-nf-client-connection-ip') || header(event, 'client-ip') || header(event, 'x-forwarded-for').split(',')[0].trim();
  if (!ip) return false;
  const now = Date.now();
  const hits = (recent.get(ip) || []).filter((t) => now - t < 10 * 60 * 1000);
  hits.push(now);
  recent.set(ip, hits);
  if (recent.size > 5000) recent.clear();
  return hits.length > 3;
}
function looksLikeBot(event, d, firstName, email) {
  if (clean(d.sb_trap, 200)) return 'honeypot';
  const elapsed = Number(d.elapsed_ms);
  if (!Number.isFinite(elapsed) || elapsed < MIN_FILL_MS) return 'too fast';
  if (!fromSite(event)) return 'not from site';
  if (randomLookingName(firstName)) return 'random name';
  if (dotPaddedGmail(email)) return 'dot-padded gmail';
  if (tooMany(event)) return 'rate limited';
  return '';
}

exports.handler = async (event) => {
  const wantsJson = String((event.headers && event.headers.accept) || '').includes('application/json');
  const done = (ok, message, back, anchor) => {
    if (wantsJson) {
      return {
        statusCode: ok ? 200 : 400,
        headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
        body: JSON.stringify({ ok, message }),
      };
    }
    // Without JavaScript the browser posted the form: send it back to the page.
    const page = /^\/[\w\-./]*$/.test(back || '') ? back : '/';
    const hash = /^[\w-]{1,60}$/.test(anchor || '') ? '#' + anchor : '';
    return { statusCode: 303, headers: { Location: page + '?signup=' + (ok ? 'ok' : 'error') + hash }, body: '' };
  };

  // A GET shows whether the webhook variable reached this function (never the URL itself),
  // so a broken setup can be checked from a browser at /.netlify/functions/newsletter-signup.
  if (event.httpMethod === 'GET') {
    const configured = webhookUrl();
    // (The old ?send_sample=1 test link was removed in Dec 2026: anything that opened it,
    // crawlers included, sent a test contact into HighLevel.)
    return {
      statusCode: 200,
      headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
      body: JSON.stringify({ ok: false, error: 'Use the signup form.', webhook_configured: Boolean(configured), webhook_looks_valid: /^https:\/\/\S+$/.test(configured) }),
    };
  }
  if (event.httpMethod !== 'POST') return done(false, 'Use the signup form.');
  const d = parse(event);
  if (!d || typeof d !== 'object') return done(false, 'Something went wrong. Please try again.');
  const page = clean(d.page, 120);
  const anchor = clean(d.anchor, 60);
  const email = clean(d.email, 254).toLowerCase();
  const firstName = clean(d.first_name, 80);
  const homes = HOMES.includes(d.homes) ? d.homes : '';
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return done(false, 'Please check your email address.', page, anchor);
  if (!firstName) return done(false, 'Please add your first name.', page, anchor);
  const bot = looksLikeBot(event, d, firstName, email);
  if (bot) {
    console.log('newsletter-signup dropped:', bot, 'name:', JSON.stringify(firstName.slice(0, 40)));
    return done(true, 'You’re in. Check your inbox for the welcome email.', page, anchor);
  }

  const url = webhookUrl();
  if (!url) return done(false, 'Signup isn’t switched on yet. Email info@strbooster.com and we’ll add you.', page, anchor);

  let forwarded;
  try {
    forwarded = await postJson(url, payloadFor(firstName, email, page, attributionFrom(d.attribution), homes));
    if (forwarded.status < 200 || forwarded.status >= 300) throw new Error('HighLevel returned ' + forwarded.status + ': ' + forwarded.text);
  } catch (err) {
    console.error('newsletter-signup failed', err.message);
    if (wantsJson) {
      return { statusCode: 502, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
        body: JSON.stringify({ ok: false, message: 'Something went wrong. Please try again, or email info@strbooster.com.', detail: err.message }) };
    }
    return done(false, 'Something went wrong. Please try again, or email info@strbooster.com.', page, anchor);
  }
  console.log('newsletter-signup forwarded', forwarded.status);
  return done(true, 'You’re in. Check your inbox for the welcome email.', page, anchor);
};
