import { chromium } from '@playwright/test';
import { copyFile, readFile } from 'node:fs/promises';
import identity from '../../marketplace/metadata.json' with { type: 'json' };

const origin = process.env.ADVISOR_PREVIEW ?? 'http://127.0.0.1:4321/codex-advisor/';
const output = new URL('../public/', import.meta.url);
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 960 }, colorScheme: 'dark', reducedMotion: 'reduce' });
  await page.goto(origin);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: new URL('screenshots/overview.png', output).pathname });
  // Element screenshots scroll the page, so keep the sticky header and skip link out of them.
  await page.addStyleTag({ content: '.site-header, .skip { visibility: hidden }' });
  await page.getByLabel('Example task').selectOption('Investigate a concurrency bug');
  await page.getByLabel('Previous matching failures').selectOption('1');
  await page.getByRole('button', { name: 'Run routing preview' }).click();
  await page.locator('#demo').screenshot({ path: new URL('screenshots/playground.png', output).pathname });
  await page.getByRole('button', { name: 'Routing policy' }).click();
  await page.locator('#architecture').screenshot({ path: new URL('screenshots/architecture.png', output).pathname });
  await page.setViewportSize({ width: 1200, height: 630 });
  await page.goto(origin);
  await page.evaluate(() => document.fonts.ready);
  const social = new URL(identity.assets.socialPreview, output);
  await page.screenshot({ path: social.pathname });
  await copyFile(social, new URL(identity.assets.marketplaceCover, output));
  await page.setViewportSize({ width: 1280, height: 640 });
  await page.goto(origin);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: new URL('social/github-preview.png', output).pathname });
  await page.setViewportSize({ width: 512, height: 512 });
  const mark = await readFile(new URL(identity.assets.mark, output), 'utf8');
  await page.setContent(`<body style="margin:0;background:#111110;display:grid;place-items:center;height:100vh"><div style="width:350px">${mark}</div></body>`);
  await page.screenshot({ path: new URL(identity.assets.marketplaceIcon, output).pathname });
} finally {
  await browser.close();
}
