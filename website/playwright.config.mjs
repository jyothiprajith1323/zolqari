import { defineConfig } from '@playwright/test';

const origin = 'http://127.0.0.1:4321';
export default defineConfig({
  testDir: './tests/browser',
  workers: 1,
  use: { baseURL: origin, browserName: 'chromium', colorScheme: 'dark', reducedMotion: 'reduce',
    trace: 'retain-on-failure' },
  webServer: { command: 'python3 -B scripts/serve.py',
    url: `${origin}/codex-advisor/`, reuseExistingServer: !process.env.CI, timeout: 30_000 },
});
