// Vercel entry point for netlify/functions/52rev-interest.js (same code on both hosts).
const adapt = require('./_lib/netlify-adapter');
const { handler } = require('../netlify/functions/52rev-interest');

module.exports = adapt(handler);
