// 52Rev beta waitlist for strbooster.com/52rev.
//
// The site's form posts here; this function checks the submission and forwards
// it to a HighLevel workflow's Inbound Webhook.
//
// Needs one Netlify environment variable:
//   GHL_52REV_WEBHOOK_URL  the URL from the "Inbound Webhook" trigger of the
//                          HighLevel 52Rev waitlist workflow. Keep it out of the
//                          repo: anyone who has the URL can add contacts directly.
//
// Bot filtering. Submissions that fail these checks get the normal success reply
// (so bots don't learn what to change) but are not sent to HighLevel:
//   - the hidden "website" field (sent from the form's rev_hp input) (a honeypot real visitors never see) is filled
//   - the form was submitted less than 3 seconds after the page loaded
//   - the request didn't come from the strbooster.com page
//   - the name is one long random-looking word (e.g. "QoiDkKpbDIqumWQVpAbJc")
//   - the address is a Gmail address padded with dots (e.g. s.m.a.rq.uez7@gmail.com)
const SITE_HOSTS = ['strbooster.com', 'www.strbooster.com'];
const MIN_FILL_MS = 3000;

const reply = (statusCode, body) => ({
  statusCode,
  headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  body: JSON.stringify(body),
});

const header = (event, name) => {
  const h = event.headers || {};
  return String(h[name] || h[name.toLowerCase()] || '');
};

// Our own domains, or the host this function is running on, so a test signup
// on a Vercel preview (or the Netlify default domain) is not dropped as a bot.
function isSiteHost(hostname, event) {
  const own = (header(event, 'x-forwarded-host') || header(event, 'host')).split(',')[0].trim().split(':')[0];
  return SITE_HOSTS.includes(hostname) || (own !== '' && hostname === own);
}
function fromSite(event) {
  const source = header(event, 'origin') || header(event, 'referer');
  try {
    return isSiteHost(new URL(source).hostname, event);
  } catch {
    return false;
  }
}

// One word, 12+ letters, with capitals scattered through it. Real names with
// inner capitals (McDonald, DeAngelo) have one or two, and are rarely one word.
function randomLookingName(name) {
  if (!/^[A-Za-z]{12,}$/.test(name)) return false;
  const innerCapitals = (name.slice(1).match(/[A-Z]/g) || []).length;
  return innerCapitals >= 3;
}

// Gmail ignores dots, so bots pad real people's addresses with them.
function dotPaddedGmail(email) {
  const [local, domain] = email.toLowerCase().split('@');
  if (!['gmail.com', 'googlemail.com'].includes(domain)) return false;
  return (local.match(/\./g) || []).length >= 3;
}

function looksLikeBot(event, d, name, email) {
  if (typeof d.website === 'string' && d.website.trim() !== '') return 'honeypot';
  if (!Number.isFinite(d.elapsed_ms) || d.elapsed_ms < MIN_FILL_MS) return 'too fast';
  if (!fromSite(event)) return 'not from site';
  if (randomLookingName(name)) return 'random name';
  if (dotPaddedGmail(email)) return 'dot-padded gmail';
  return '';
}

exports.handler = async (event) => {
  // A GET shows whether the webhook variable reached this function (never the URL itself),
  // so a broken setup can be checked from a browser at /.netlify/functions/52rev-interest.
  if (event.httpMethod === 'GET') {
    return reply(200, { ok: false, error: 'Use the waitlist form.', webhook_configured: Boolean(process.env.GHL_52REV_WEBHOOK_URL) });
  }
  if (event.httpMethod !== 'POST') return reply(405, { ok: false, error: 'Use the waitlist form.' });

  let d;
  try {
    if (!event.body || event.body.length > 8192) throw Error();
    d = JSON.parse(event.body);
  } catch {
    return reply(400, { ok: false, error: 'Invalid form data.' });
  }
  if (
    !d ||
    typeof d.name !== 'string' || !d.name.trim() || d.name.length > 120 ||
    typeof d.email !== 'string' || d.email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email) ||
    !Number.isInteger(d.property_count) || d.property_count < 1 || d.property_count > 10000 ||
    d.consent !== true
  ) {
    return reply(400, { ok: false, error: 'Check your name, email, property count and consent.' });
  }

  const name = d.name.trim();
  const email = d.email.trim();
  const bot = looksLikeBot(event, d, name, email);
  if (bot) {
    console.log('52rev-interest: dropped submission (' + bot + ')');
    return reply(200, { ok: true });
  }

  const webhook = process.env.GHL_52REV_WEBHOOK_URL;
  if (!webhook) {
    console.error('52rev-interest: GHL_52REV_WEBHOOK_URL is not set');
    return reply(500, { ok: false, error: 'Submission could not be confirmed.', code: 'webhook_not_configured' });
  }

  const [first_name, ...last] = name.split(/\s+/);
  const incoming = d.attribution && typeof d.attribution === 'object' ? d.attribution : {};
  const attribution = {};
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']) {
    attribution[key] = typeof incoming[key] === 'string' ? incoming[key].replace(/[\u0000-\u001f\u007f]/g, '').slice(0, 150) : '';
  }
  attribution.landing_page = '';
  try {
    const url = new URL(incoming.landing_page);
    if (['https:', 'http:'].includes(url.protocol) && SITE_HOSTS.includes(url.hostname)) {
      attribution.landing_page = (url.origin + url.pathname).slice(0, 500);
    }
  } catch {}
  attribution.referring_host =
    typeof incoming.referring_host === 'string' && /^[a-z0-9.-]{1,253}$/i.test(incoming.referring_host) ? incoming.referring_host : '';

  const payload = {
    name,
    first_name,
    last_name: last.join(' '),
    email,
    property_count: d.property_count,
    source: 'STR Booster website',
    interest: '52Rev beta waitlist',
    form_id: '52rev-beta-waitlist',
    consent: true,
    consent_text: 'Email me about 52Rev beta access and updates. I can unsubscribe at any time.',
    submitted_at: new Date().toISOString(),
    test_submission: false,
    ...attribution,
  };

  try {
    const r = await fetch(webhook, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(10000),
    });
    if (r.ok) return reply(200, { ok: true });
    console.error('52rev-interest: HighLevel webhook returned ' + r.status);
    return reply(502, { ok: false, error: 'Submission could not be confirmed.', code: 'webhook_' + r.status });
  } catch (e) {
    console.error('52rev-interest: HighLevel webhook request failed: ' + (e && e.message));
    return reply(502, { ok: false, error: 'Submission could not be confirmed.', code: 'webhook_unreachable' });
  }
};
