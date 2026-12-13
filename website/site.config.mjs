import metadata from '../marketplace/metadata.json' with { type: 'json' };

export const identity = metadata;

export function siteConfig(value = metadata.website) {
  const url = new URL(value);
  if (url.protocol !== 'https:' || url.username || url.password || url.search || url.hash) {
    throw new Error('The canonical website setting must be an HTTPS URL without credentials, query or fragment.');
  }
  return { origin: url.origin, base: url.pathname.replace(/\/+$/, '') || '/' };
}

export function environmentSiteConfig() {
  return siteConfig(process.env.ADVISOR_SITE_URL);
}
