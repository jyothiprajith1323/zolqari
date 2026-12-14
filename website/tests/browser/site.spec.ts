import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { environmentSiteConfig, identity } from '../../site.config.mjs';

const config = environmentSiteConfig();
const base = config.base.replace(/\/$/, '') + '/';

for (const width of [320, 375, 390, 768, 1024, 1440, 1920]) {
  test(`navigation, routing and layout at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    const unsuccessful: string[] = [];
    page.on('response', (response) => {
      if (!response.ok() && response.status() !== 304 && response.url().includes('127.0.0.1')) {
        unsuccessful.push(response.url());
      }
    });
    const response = await page.goto(base);
    expect(response?.ok()).toBe(true);
    await page.evaluate(() => document.fonts.ready);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    await expect(page.getByRole('heading', { level: 1 })).toContainText(identity.headline[0]);
    const nav = page.getByRole('navigation', { name: 'Main navigation' });
    if (width <= 860) {
      const menu = page.getByRole('button', { name: 'Menu' });
      await menu.click();
      await expect(nav).toBeVisible();
      await nav.getByRole('link', { name: 'Interactive Demo' }).click();
      await expect(menu).toHaveAttribute('aria-expanded', 'false');
    } else await nav.getByRole('link', { name: 'Interactive Demo' }).click();
    await expect(page).toHaveURL(new RegExp(`${base}playground/$`));
    await page.getByLabel('Example task').selectOption('Investigate a concurrency bug');
    await expect(page.locator('[data-result="agent"]')).toHaveText('advisor_diagnosis');
    await page.getByLabel('Resource constraints').selectOption('busy');
    await page.getByLabel('Previous matching failures').selectOption('1');
    await page.getByRole('button', { name: 'Run routing preview' }).click();
    await expect(page.locator('[data-result="action"]')).toHaveText('escalate');
    await expect(page.locator('[data-result="delegation"]')).toHaveText('Advisory only');
    await page.getByRole('button', { name: 'Classification' }).click();
    await expect(page.locator('#node-detail')).toContainText('complexity and risk floors');
    expect(unsuccessful).toEqual([]);
  });
}

test('clipboard, keyboard, theme, checkpoint and policy alerts', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused();
  const menu = page.getByRole('button', { name: 'Menu' });
  await menu.focus();
  await page.keyboard.press('Enter');
  await expect(menu).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Escape');
  await expect(menu).toBeFocused();
  await expect(menu).toHaveAttribute('aria-expanded', 'false');
  await page.getByLabel('Theme', { exact: true }).selectOption('light');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  const copy = page.getByRole('button', { name: 'Copy command for Install the standalone skill' });
  await copy.click();
  await expect(copy).toHaveText('Copied');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('bash scripts/install.sh --global --skill-only');
  await page.getByLabel('Task objective').fill('   ');
  await page.getByRole('button', { name: 'Run routing preview' }).click();
  await expect(page.getByRole('alert')).toContainText('Enter an engineering task');
  await page.getByLabel('Task objective').fill('Check authorization boundaries');
  await page.getByLabel('Remaining usage (simulated)').selectOption('12');
  await page.getByRole('button', { name: 'Run routing preview' }).click();
  await expect(page.locator('[data-result="action"]')).toHaveText('checkpoint');
  await expect(page.locator('#route-announcement')).toContainText('conservation');
  expect(await page.locator('.typed').evaluate((el) => parseFloat(getComputedStyle(el).animationDuration))).toBeLessThan(0.001);
});

for (const theme of ['dark', 'light']) {
  test(`automated accessibility on home and docs in ${theme}`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: theme === 'light' ? 'light' : 'dark' });
    for (const path of [base, base + 'docs/']) {
      await page.goto(path);
      const report = await new AxeBuilder({ page }).analyze();
      expect(report.violations.map(({ id, nodes }) => ({ id, targets: nodes.map((node) => node.target) }))).toEqual([]);
    }
  });
}

test('the mobile hero visual stays in place while both fonts load', async ({ page }) => {
  await page.setViewportSize({ width: 412, height: 823 });
  let releaseFonts!: () => void;
  const fontGate = new Promise<void>((resolve) => { releaseFonts = resolve; });
  await page.route('**/*.woff2', async (route) => {
    await fontGate;
    await route.continue();
  });
  const visual = page.locator('.hero-visual');
  let before;
  try {
    await page.goto(base, { waitUntil: 'domcontentloaded' });
    await expect(visual).toBeVisible();
    before = await visual.boundingBox();
  } finally {
    releaseFonts();
  }
  await page.evaluate(() => document.fonts.ready);
  const after = await visual.boundingBox();
  expect(Math.abs(before!.y - after!.y)).toBeLessThanOrEqual(1);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
});

test('the planner module loads on interaction and the first route completes', async ({ page }) => {
  const plannerRequests: string[] = [];
  page.on('request', (req) => {
    if (/\/_astro\/simulate\..*\.js$/.test(new URL(req.url()).pathname)) plannerRequests.push(req.url());
  });
  await page.goto(base);
  expect(plannerRequests).toHaveLength(0);
  await page.getByLabel('Example task').selectOption('Investigate a concurrency bug');
  await expect(page.locator('[data-result="agent"]')).toHaveText('advisor_diagnosis');
  expect(plannerRequests).toHaveLength(1);
});

test('deep links, input privacy, and package delivery under the Pages base', async ({ page, request }) => {
  const remote: string[] = [];
  page.on('request', (req) => { if (!req.url().startsWith('http://127.0.0.1:4321/')) remote.push(req.url()); });
  await page.goto(base + '#demo');
  await page.getByLabel('Task objective').fill('Private synthetic test objective');
  await page.getByRole('button', { name: 'Run routing preview' }).click();
  expect(remote).toEqual([]);
  await page.goto(base + 'docs/#downloads');
  await expect(page.getByRole('heading', { name: 'Distribution packages' })).toBeInViewport();
  const links = await page.getByRole('link', { name: /^Download / }).all();
  expect(links.length).toBe(5);
  for (const link of links) {
    const href = await link.getAttribute('href');
    expect(href?.startsWith(base + 'downloads/')).toBe(true);
    const archive = await request.get(href!);
    expect(archive.ok()).toBe(true);
    expect((await archive.body()).subarray(0, 2).toString()).toBe('PK');
  }
  expect(await (await request.get(base + 'sitemap.xml')).text()).toContain(config.origin + base + 'docs/');
  expect(await (await request.get(base + 'robots.txt')).text()).toContain('sitemap.xml');
});

test('required routes, canonical URLs and static host headers', async ({ page, request }) => {
  const routes = ['', 'playground/', 'docs/', 'install/', 'compatibility/', 'architecture/',
    'changelog/', 'marketplace/', 'privacy/', '404.html'];
  const titles = new Set<string>();
  for (const route of routes) {
    const pageResponse = await page.goto(base + route);
    expect(pageResponse?.ok()).toBe(true);
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', config.origin + base + route);
    titles.add(await page.title());
  }
  expect(titles.size).toBe(routes.length);
  const headers = await (await request.get(base + '_headers')).text();
  expect(headers).toContain("frame-ancestors 'none'");
  expect(headers).toContain('Cache-Control: public, max-age=31536000, immutable');
  const missing = await request.get(base + 'missing-test-page/');
  expect(missing.status()).toBe(404);
  expect(await missing.text()).toContain(`Return to ${identity.name}`);
});
