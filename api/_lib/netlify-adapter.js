// Runs a Netlify-style function handler ({ httpMethod, headers, body } in,
// { statusCode, headers, body } out) as a Vercel serverless function, so the
// same code in netlify/functions/ serves the site on both hosts.
// vercel.json rewrites /.netlify/functions/<name> to /api/<name>, so the forms
// keep posting to the address they already use.
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on('data', (c) => {
      size += c.length;
      // The handlers reject bodies over 8 KB; stop reading well past that.
      if (size <= 65536) chunks.push(c);
    });
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
    req.on('error', reject);
  });
}

module.exports = function adapt(handler) {
  return async function vercelFunction(req, res) {
    const url = new URL(req.url, 'http://localhost');
    const event = {
      httpMethod: req.method,
      headers: req.headers,
      path: url.pathname,
      queryStringParameters: Object.fromEntries(url.searchParams),
      body: req.method === 'GET' || req.method === 'HEAD' ? '' : await readBody(req),
      isBase64Encoded: false,
    };
    const result = (await handler(event, {})) || {};
    res.statusCode = result.statusCode || 200;
    for (const [key, value] of Object.entries(result.headers || {})) res.setHeader(key, value);
    res.end(result.body || '');
  };
};
