import { defineConfig } from 'astro/config';
import { environmentSiteConfig } from './site.config.mjs';

const { origin, base } = environmentSiteConfig();

export default defineConfig({
  site: origin,
  base,
  trailingSlash: 'always',
  output: 'static',
});
