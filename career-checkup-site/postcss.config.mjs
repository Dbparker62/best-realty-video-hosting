// Plain CSS only. This file stops Next.js from falling back to the repo root's
// Tailwind config, whose packages aren't installed for this site on Vercel.
/** @type {import('postcss-load-config').Config} */
const config = {
  plugins: {},
}

export default config
