// Vercel entry point for netlify/functions/newsletter-signup.js (same code on both hosts).
const adapt = require('./_lib/netlify-adapter');
const { handler } = require('../netlify/functions/newsletter-signup');

module.exports = adapt(handler);
