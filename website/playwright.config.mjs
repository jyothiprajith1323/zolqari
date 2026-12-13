import { defineConfig } from '@playwright/test';
import { environmentSiteConfig } from './site.config.mjs';

const origin = 'http://127.0.0.1:4321';
const { base } = environmentSiteConfig();
export default defineConfig({
  testDir: './tests/browser',
  workers: 1,
  use: { baseURL: origin, browserName: 'chromium', colorScheme: 'dark', reducedMotion: 'reduce',
    trace: 'retain-on-failure' },
  webServer: { command: 'python3 -B scripts/serve.py',
    url: new URL(base, origin).href.replace(/\/$/, '') + '/', reuseExistingServer: !process.env.CI, timeout: 30_000 },
});
