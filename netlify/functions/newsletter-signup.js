// Newsletter signup for strbooster.com (home, /playbook, /skills).
//
// The site's own form posts here; this function forwards the signup to a
// HighLevel workflow's Inbound Webhook, so the webhook URL never appears in
// the page source and bots can't post to it directly.
//
// Optional Netlify environment variable (a built-in fallback is below):
//   GHL_SIGNUP_WEBHOOK_URL  the URL from the "Inbound Webhook" trigger of the
//                           HighLevel workflow "Newsletter welcome".
// The workflow maps first_name and email to the contact, adds the tags and
// sends the welcome email.
const https = require('https');
const TAGS = 'str-booster-brief,free-playbook';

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

const payloadFor = (firstName, email, page) => ({
  first_name: firstName,
  email,
  tags: TAGS,
  source: 'strbooster.com' + (page || '/'),
  page: page || '/',
  signed_up_at: new Date().toISOString(),
});

const clean = (value, max) =>
  typeof value === 'string' ? value.replace(/[\u0000-\u001f\u007f]/g, '').trim().slice(0, max) : '';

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
    // ?send_sample=1 forwards one fixed test contact to HighLevel and reports its answer,
    // so the workflow's trigger can be given a sample and the connection checked from a browser.
    const q = event.queryStringParameters || {};
    if (q.send_sample === '1') {
      let result;
      try { result = await postJson(configured, payloadFor('Website Test', 'website-test@strbooster.com', '/sample')); }
      catch (err) { result = { error: err.message }; }
      return {
        statusCode: 200,
        headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
        body: JSON.stringify({ sample_sent: true, node: process.version, highlevel: result }),
      };
    }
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
  // Honeypot: people never fill the hidden "sb_trap" field. It used to be called
  // "company", which browser autofill filled in for real visitors, silently
  // dropping their signups.
  if (clean(d.sb_trap, 200)) return done(true, 'You’re in.', page, anchor);

  const email = clean(d.email, 254).toLowerCase();
  const firstName = clean(d.first_name, 80);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return done(false, 'Please check your email address.', page, anchor);

  const url = webhookUrl();
  if (!url) return done(false, 'Signup isn’t switched on yet. Email info@strbooster.com and we’ll add you.', page, anchor);

  let forwarded;
  try {
    forwarded = await postJson(url, payloadFor(firstName, email, page));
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
