import { expect, test, type Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { environmentSiteConfig, identity } from '../../site.config.mjs';

const config = environmentSiteConfig();
const base = config.base.replace(/\/$/, '') + '/';
const home = config.origin + base;
const release = `v${identity.publishedRelease}`;
const downloadPrefix = `${identity.repositoryUrl}/releases/download/${release}/`;
const fields = ['category', 'risk', 'effort', 'check', 'next'] as const;

const examples = {
  typo: { text: 'Fix a typo in an error message', category: 'Trivial change', risk: 'Low', effort: 'Low',
    check: 'Inspect the diff', reason: '“typo” matches the policy’s trivial keywords' },
  'failing-test': { text: 'Fix the failing unit test for date parsing', category: 'Routine change', risk: 'Low', effort: 'Low',
    check: 'Run focused tests', reason: '“unit test” matches the policy’s routine keywords' },
  concurrency: { text: 'Investigate a concurrency bug in the job queue worker', category: 'Debugging', risk: 'High', effort: 'High',
    check: 'Reproduce the failure', reason: '“concurrency” matches the policy’s debugging keywords' },
} as const;

const result = (page: Page, key: string) => page.getByTestId(`result-${key}`);

async function changedFields(page: Page) {
  return page.locator('[data-testid="simulator"] [data-field][data-changed]').evaluateAll(
    (nodes) => nodes.map((node) => (node as HTMLElement).dataset.field));
}

/** The switch input sits under its visual track, so flip it the way a pointer user does: through its label. */
async function flip(page: Page, testId: string, on: boolean) {
  const input = page.getByTestId(testId);
  if ((await input.isChecked()) !== on) await page.locator(`label[for="${await input.getAttribute('id')}"]`).click();
  if (on) await expect(input).toBeChecked();
  else await expect(input).not.toBeChecked();
}

async function noHorizontalOverflow(page: Page, width: number) {
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
}

test.describe('hero', () => {
  test('headline, calls to action and the stable release link', async ({ page }) => {
    await page.goto(base);
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('How much work does this change need?');
    const tryLink = page.getByTestId('cta-try');
    await expect(tryLink).toHaveAttribute('href', '#try');
    await expect(page.getByTestId('cta-install')).toHaveAttribute('href', '#install');
    await expect(page.locator('#install')).toHaveCount(1);
    const stable = page.getByTestId('stable-version');
    await expect(stable).toHaveText(release);
    await expect(stable).toHaveAttribute('href', `${identity.repositoryUrl}/releases/tag/${release}`);
    await tryLink.click();
    await expect(page.getByTestId('task-input')).toBeFocused();
    await expect(page.getByTestId('simulation-label')).toContainText('no model is called');
  });
});

test.describe('task simulator', () => {
  for (const [id, expected] of Object.entries(examples)) {
    test(`example ${id} shows category, risk, effort, first check and reason`, async ({ page }) => {
      await page.goto(base);
      await page.getByTestId(`example-${id}`).check();
      await expect(page.getByTestId('task-input')).toHaveValue(expected.text);
      await expect(result(page, 'category')).toHaveText(expected.category);
      await expect(result(page, 'risk')).toHaveText(expected.risk);
      await expect(result(page, 'effort')).toHaveText(expected.effort);
      await expect(result(page, 'check')).toContainText(expected.check);
      await expect(result(page, 'next')).toHaveText('Start with the suggested effort');
      await expect(result(page, 'reason')).toContainText(expected.reason);
      await expect(page.getByTestId('plan-text')).toContainText(`Task: ${expected.text}`);
      // The first example is selected on load, so only a change of example writes the parameter.
      if (id !== 'typo') await expect(page).toHaveURL(new URL(`${base}?example=${id}`, page.url()).href);
    });
  }

  test('editing the text updates the result and announces it', async ({ page }) => {
    await page.goto(base);
    await page.getByTestId('task-input').fill('Refactor the authentication module');
    await expect(result(page, 'category')).toHaveText('Security');
    await expect(result(page, 'risk')).toHaveText('High');
    await expect(result(page, 'reason')).toContainText('“authentication” matches the policy’s security keywords');
    await expect(page.getByTestId('announcement')).toContainText('Suggestion: Security, high risk, high effort.');
    for (const id of Object.keys(examples)) await expect(page.getByTestId(`example-${id}`)).not.toBeChecked();
  });

  test('Consequential changes the decision, marks changed fields and announces why', async ({ page }) => {
    await page.goto(base);
    await flip(page, 'toggle-consequential', true);
    await expect(result(page, 'category')).toHaveText('Security');
    await expect(result(page, 'risk')).toHaveText('High');
    await expect(result(page, 'effort')).toHaveText('High');
    await expect(result(page, 'check')).toContainText('Trace trust boundaries');
    await expect(result(page, 'reason')).toContainText('You marked it consequential');
    await expect.poll(() => changedFields(page)).toEqual(['category', 'risk', 'effort', 'check']);
    const why = page.getByTestId('change-explanation');
    await expect(why).toBeVisible();
    await expect(why).toContainText('Changed: category trivial change → security; risk low → high');
    await expect(page.getByTestId('announcement')).toHaveText(await why.textContent() ?? '');
    await flip(page, 'toggle-consequential', false);
    await expect(result(page, 'category')).toHaveText('Trivial change');
    await expect(why).toContainText('Without the consequential mark');
    await expect(page.getByTestId('announcement')).toContainText('Without the consequential mark');
  });

  test('Same failure after a correction escalates and marks only the fields that changed', async ({ page }) => {
    await page.goto(base);
    await flip(page, 'toggle-repeated', true);
    await expect(result(page, 'effort')).toHaveText('Medium');
    await expect(result(page, 'next')).toHaveText('Escalate once: run one bounded diagnosis before retrying');
    await expect.poll(() => changedFields(page)).toEqual(['effort', 'next']);
    await expect(page.getByTestId('announcement')).toContainText('escalates once for a bounded diagnosis');

    await flip(page, 'toggle-repeated', false);
    await page.getByTestId('example-concurrency').check();
    await expect(result(page, 'category')).toHaveText('Debugging');
    await flip(page, 'toggle-repeated', true);
    await expect(result(page, 'effort')).toHaveText('High');
    await expect(result(page, 'next')).toHaveText('Escalate once: run one bounded diagnosis before retrying');
    await expect.poll(() => changedFields(page)).toEqual(['next']);
    await expect(page.getByTestId('change-explanation')).toContainText('Changed: next step.');
  });

  test('reset restores the typo example and clears toggles and marks', async ({ page }) => {
    await page.goto(base + '?example=concurrency');
    await expect(result(page, 'category')).toHaveText('Debugging');
    await flip(page, 'toggle-consequential', true);
    await flip(page, 'toggle-repeated', true);
    await page.getByTestId('reset').click();
    await expect(page.getByTestId('task-input')).toHaveValue(examples.typo.text);
    await expect(page.getByTestId('example-typo')).toBeChecked();
    await expect(page.getByTestId('toggle-consequential')).not.toBeChecked();
    await expect(page.getByTestId('toggle-repeated')).not.toBeChecked();
    await expect(result(page, 'category')).toHaveText('Trivial change');
    await expect(page.getByTestId('change-explanation')).toBeHidden();
    await expect.poll(() => changedFields(page)).toEqual([]);
    await expect(page.getByTestId('announcement')).toContainText('Reset to the typo example.');
    expect(new URL(page.url()).searchParams.has('example')).toBe(false);
  });

  test('effort meter follows the suggested effort', async ({ page }) => {
    await page.goto(base);
    const meter = page.getByTestId('effort-meter');
    await expect(meter).toHaveAttribute('aria-hidden', 'true');
    await expect(meter).toHaveAttribute('data-level', '1');
    await page.getByTestId('example-concurrency').check();
    await expect(meter).toHaveAttribute('data-level', '3');
    await page.getByTestId('task-input').fill('   ');
    await expect(meter).toHaveAttribute('data-level', '0');
  });

  test('empty input shows the empty state', async ({ page }) => {
    await page.goto(base);
    await page.getByTestId('task-input').fill('   ');
    await expect(page.getByTestId('empty-state')).toBeVisible();
    for (const key of fields) await expect(result(page, key)).toHaveText('—');
    await expect(page.getByTestId('copy-plan')).toBeDisabled();
    await expect(page.getByTestId('announcement')).toContainText('No task entered');
    await page.getByTestId('task-input').fill('Fix a typo in an error message');
    await expect(page.getByTestId('empty-state')).toBeHidden();
    await expect(result(page, 'category')).toHaveText('Trivial change');
    await expect(page.getByTestId('copy-plan')).toBeEnabled();
  });

  test('keyboard-only operation of the simulator', async ({ page }) => {
    await page.goto(base);
    await page.getByTestId('example-typo').focus();
    await page.keyboard.press('ArrowRight');
    await expect(page.getByTestId('example-failing-test')).toBeChecked();
    await expect(page.getByTestId('example-failing-test')).toBeFocused();
    await expect(result(page, 'category')).toHaveText('Routine change');
    await page.keyboard.press('ArrowRight');
    await expect(result(page, 'category')).toHaveText('Debugging');
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('task-input')).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('toggle-consequential')).toBeFocused();
    await page.keyboard.press('Space');
    await expect(page.getByTestId('toggle-consequential')).toBeChecked();
    await expect(result(page, 'category')).toHaveText('Security');
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('toggle-repeated')).toBeFocused();
    await page.keyboard.press('Space');
    await expect(result(page, 'next')).toHaveText('Escalate once: run one bounded diagnosis before retrying');
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('copy-plan')).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('reset')).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(result(page, 'category')).toHaveText('Trivial change');
  });

  test('?example deep link selects the example and editing removes it', async ({ page }) => {
    await page.goto(base + '?example=failing-test');
    await expect(page.getByTestId('example-failing-test')).toBeChecked();
    await expect(page.getByTestId('task-input')).toHaveValue(examples['failing-test'].text);
    await expect(result(page, 'category')).toHaveText('Routine change');
    await page.getByTestId('task-input').press('End');
    await page.getByTestId('task-input').pressSequentially(' now');
    await expect(page.getByTestId('example-failing-test')).not.toBeChecked();
    await expect.poll(() => new URL(page.url()).searchParams.has('example')).toBe(false);
  });

  test('deep link works on the playground page', async ({ page }) => {
    await page.goto(base + 'playground/?example=concurrency');
    await expect(page.getByTestId('example-concurrency')).toBeChecked();
    await expect(result(page, 'category')).toHaveText('Debugging');
  });

  test('an unknown ?example is ignored and removed from the address', async ({ page }) => {
    await page.goto(base + '?example=drop-table');
    await expect(page.getByTestId('example-typo')).toBeChecked();
    await expect(result(page, 'category')).toHaveText('Trivial change');
    await expect.poll(() => new URL(page.url()).searchParams.has('example')).toBe(false);
  });

  test('user text never reaches the address bar or the network', async ({ page, context }) => {
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    const secret = 'Private synthetic objective zq7731';
    const remote: string[] = [];
    const leaked: string[] = [];
    page.on('request', (req) => {
      if (!req.url().startsWith('http://127.0.0.1:4321/')) remote.push(req.url());
      if (req.url().includes('zq7731') || (req.postData() ?? '').includes('zq7731')) leaked.push(req.url());
    });
    await page.goto(base + '?example=concurrency');
    await page.getByTestId('task-input').fill(secret);
    await flip(page, 'toggle-consequential', true);
    await flip(page, 'toggle-repeated', true);
    await page.getByTestId('copy-plan').click();
    await expect(page.getByTestId('copy-plan')).toHaveText('Copied');
    const href = await page.evaluate(() => location.href);
    expect(href).not.toContain('zq7731');
    expect(href).not.toContain(encodeURIComponent(secret));
    expect(new URL(href).search).toBe('');
    expect(remote).toEqual([]);
    expect(leaked).toEqual([]);
  });

  test('copy button copies the plan', async ({ page, context }) => {
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.goto(base);
    const copy = page.getByTestId('copy-plan');
    await copy.click();
    await expect(copy).toHaveText('Copied');
    await expect(page.getByTestId('copy-status')).toHaveText('Plan copied to the clipboard.');
    const plan = await page.getByTestId('plan-text').textContent();
    expect(plan).toContain('Task: Fix a typo in an error message');
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(plan);
  });

  test('copy falls back to selecting the plan when the clipboard throws', async ({ page }) => {
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {
        configurable: true, value: { writeText: () => Promise.reject(new Error('blocked')) },
      });
    });
    await page.goto(base);
    const copy = page.getByTestId('copy-plan');
    await copy.click();
    await expect(copy).toHaveText('Text selected');
    await expect(page.getByTestId('copy-status')).toContainText('Clipboard unavailable');
    await expect(page.locator('#plan-details')).toHaveAttribute('open', '');
    const plan = await page.getByTestId('plan-text').textContent();
    expect(await page.evaluate(() => window.getSelection()?.toString())).toBe(plan);
  });

  test('install command copy also falls back when the clipboard is missing', async ({ page }) => {
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined });
    });
    await page.goto(base + 'install/');
    const button = page.getByRole('button', { name: 'Copy command for Install' }).first();
    await button.click();
    await expect(button).toHaveText('Text selected');
  });

  test('playground advanced inputs change the decision', async ({ page }) => {
    await page.goto(base + 'playground/');
    await page.getByText('More policy inputs').click();
    await page.getByTestId('remaining-select').selectOption('12');
    await expect(result(page, 'next')).toContainText('Checkpoint');
    await expect(result(page, 'reason')).toContainText('simulated usage level');
  });

  test('the planner modules load only on interaction', async ({ page }) => {
    const engine: string[] = [];
    page.on('request', (req) => {
      if (/\/_astro\/(simulate|explain)\.[^/]*\.js$/.test(new URL(req.url()).pathname)) engine.push(req.url());
    });
    await page.goto(base);
    await page.waitForLoadState('networkidle');
    expect(engine).toHaveLength(0);
    await page.getByTestId('example-concurrency').check();
    await expect(result(page, 'category')).toHaveText('Debugging');
    expect(engine.length).toBeGreaterThan(0);
  });
});

test.describe('motion', () => {
  test('reduced motion marks changes without animating them', async ({ page }) => {
    await page.goto(base);
    await flip(page, 'toggle-consequential', true);
    await expect.poll(() => changedFields(page)).toHaveLength(4);
    await expect(page.locator('.sim-field.flash')).toHaveCount(0);
  });

  test.describe('without a reduced-motion preference', () => {
    test.use({ reducedMotion: 'no-preference' });
    test('changed fields flash', async ({ page }) => {
      await page.goto(base);
      await flip(page, 'toggle-consequential', true);
      await expect(page.locator('.sim-field.flash')).toHaveCount(4);
    });
  });
});

test.describe('install selector', () => {
  const visibleVariant = (page: Page) => page.locator('[data-install]:visible');

  for (const path of ['', 'install/']) {
    test(`variants on /${path}`, async ({ page }) => {
      await page.goto(base + path);
      await expect(visibleVariant(page)).toHaveCount(1);
      await expect(page.getByTestId('install-skill-user')).toBeVisible();
      await expect(page.getByTestId('install-skill-user')).toContainText('bash scripts/install.sh --global --skill-only');
      await page.getByTestId('install-scope-project').check();
      await expect(page.getByTestId('install-skill-project')).toBeVisible();
      await expect(page.getByTestId('install-skill-project')).toContainText('--project "/path/to/project" --skill-only');
      await flip(page, 'install-persistent', true);
      await expect(page.getByTestId('install-skill-project-persistent')).toBeVisible();
      await page.getByTestId('install-scope-user').check();
      await expect(page.getByTestId('install-skill-user-persistent')).toBeVisible();
      await expect(page.getByTestId('install-skill-user-persistent')).toContainText('--persistent --allow-global-instructions');
      await page.getByTestId('install-client-plugin').check();
      await expect(page.getByTestId('install-plugin')).toBeVisible();
      await expect(visibleVariant(page)).toHaveCount(1);
      await expect(page.getByTestId('install-scope-user')).toBeDisabled();
      await expect(page.getByTestId('install-persistent')).toBeDisabled();
      await expect(page.locator('#install-scope-note')).toBeVisible();
      await page.getByTestId('install-client-skill').check();
      await expect(page.getByTestId('install-skill-user-persistent')).toBeVisible();
    });
  }

  test('keyboard-only operation of the install selector', async ({ page }) => {
    await page.goto(base + 'install/');
    await page.getByTestId('install-client-skill').focus();
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('install-scope-user')).toBeFocused();
    await page.keyboard.press('ArrowRight');
    await expect(page.getByTestId('install-scope-project')).toBeChecked();
    await expect(page.getByTestId('install-skill-project')).toBeVisible();
    await page.keyboard.press('Tab');
    await expect(page.getByTestId('install-persistent')).toBeFocused();
    await page.keyboard.press('Space');
    await expect(page.getByTestId('install-skill-project-persistent')).toBeVisible();
    await page.getByTestId('install-client-skill').focus();
    await page.keyboard.press('ArrowRight');
    await expect(page.getByTestId('install-client-plugin')).toBeChecked();
    await expect(page.getByTestId('install-plugin')).toBeVisible();
  });
});

test.describe('without JavaScript', () => {
  test.use({ javaScriptEnabled: false });

  test('the homepage shows the static suggestion and every install variant', async ({ page }) => {
    await page.goto(base);
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('How much work does this change need?');
    await expect(result(page, 'category')).toHaveText('Trivial change');
    await expect(result(page, 'risk')).toHaveText('Low');
    await expect(result(page, 'reason')).toContainText('“typo” matches');
    // Playwright's script switch leaves the HTML parser in scripting mode, so <noscript> never renders here: check the served markup.
    const html = await (await page.request.get(base)).text();
    expect(html).toMatch(/<noscript><p class="hint">JavaScript is off, so this shows the suggestion for the typo example\./);
    await expect(page.getByTestId('copy-plan')).toBeHidden();
    await expect(page.getByTestId('reset')).toBeHidden();
    await expect(page.getByTestId('example-picker')).toBeHidden();
    await expect(page.getByTestId('toggle-consequential')).toBeHidden();
    await expect(page.locator('#install-controls')).toBeHidden();
    await expect(page.locator('[data-install]')).toHaveCount(5);
    for (const variant of await page.locator('[data-install]').all()) await expect(variant).toBeVisible();
    await expect(page.locator('[data-copy]').first()).toBeHidden();
  });

  test('the install page lists every variant', async ({ page }) => {
    await page.goto(base + 'install/');
    for (const variant of await page.locator('[data-install]').all()) await expect(variant).toBeVisible();
  });
});

test.describe('theme', () => {
  test('the theme toggle persists across reloads', async ({ page }) => {
    await page.goto(base);
    const theme = page.getByLabel('Theme', { exact: true });
    await theme.selectOption('light');
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
    await page.reload();
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
    await expect(theme).toHaveValue('light');
    await page.goto(base + 'docs/');
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
    await theme.selectOption('dark');
    await page.reload();
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
    await theme.selectOption('system');
    await page.reload();
    await expect(page.locator('html')).not.toHaveAttribute('data-theme', /.+/);
  });

  test('the two themes render different backgrounds', async ({ page }) => {
    const background = () => page.evaluate(() => getComputedStyle(document.body).backgroundColor);
    await page.goto(base);
    await page.getByLabel('Theme', { exact: true }).selectOption('dark');
    const dark = await background();
    await page.getByLabel('Theme', { exact: true }).selectOption('light');
    expect(await background()).not.toBe(dark);
  });
});

test.describe('navigation and header', () => {
  test('skip link, mobile menu and Escape', async ({ page }) => {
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
  });
});

for (const fontWidth of [320, 375, 390, 412, 768]) test(`the hero simulator stays in place while both fonts load at ${fontWidth}px`, async ({ page }) => {
  await page.setViewportSize({ width: fontWidth, height: 823 });
  let releaseFonts!: () => void;
  const fontGate = new Promise<void>((resolve) => { releaseFonts = resolve; });
  await page.route('**/*.woff2', async (route) => {
    await fontGate;
    await route.continue();
  });
  const simulator = page.getByTestId('simulator');
  let before;
  try {
    await page.goto(base, { waitUntil: 'domcontentloaded' });
    await expect(simulator).toBeVisible();
    before = await simulator.boundingBox();
  } finally {
    releaseFonts();
  }
  await page.evaluate(() => document.fonts.ready);
  const after = await simulator.boundingBox();
  expect(Math.abs(before!.y - after!.y)).toBeLessThanOrEqual(1);
  await noHorizontalOverflow(page, fontWidth);
});

for (const width of [320, 375, 390, 768, 1024, 1366, 1920]) {
  test(`layout and navigation at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    const unsuccessful: string[] = [];
    page.on('response', (response) => {
      if (!response.ok() && response.status() !== 304 && response.url().includes('127.0.0.1')) unsuccessful.push(response.url());
    });
    const response = await page.goto(base);
    expect(response?.ok()).toBe(true);
    await noHorizontalOverflow(page, width);
    await flip(page, 'toggle-consequential', true);
    await noHorizontalOverflow(page, width);
    const nav = page.getByRole('navigation', { name: 'Main navigation' });
    if (width <= 860) {
      const menu = page.getByRole('button', { name: 'Menu' });
      await menu.click();
      await expect(nav).toBeVisible();
      await nav.getByRole('link', { name: 'Interactive Demo' }).click();
      await expect(menu).toHaveAttribute('aria-expanded', 'false');
    } else await nav.getByRole('link', { name: 'Interactive Demo' }).click();
    await expect(page).toHaveURL(new RegExp(`${base}playground/$`));
    await noHorizontalOverflow(page, width);
    await page.getByTestId('example-concurrency').check();
    await page.getByText('More policy inputs').click();
    await expect(result(page, 'category')).toHaveText('Debugging');
    await noHorizontalOverflow(page, width);
    expect(unsuccessful).toEqual([]);
  });
}

for (const theme of ['dark', 'light'] as const) {
  test(`no automated accessibility violations in ${theme}`, async ({ page }) => {
    test.setTimeout(150_000);
    await page.addInitScript((value) => localStorage.setItem('advisor-theme', value), theme);
    await page.emulateMedia({ colorScheme: theme });
    const report: { path: string; id: string; impact: string | null | undefined; targets: unknown[] }[] = [];
    for (const path of ['', 'playground/', 'install/', 'docs/', 'missing-test-page/']) {
      await page.goto(base + path);
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme);
      if (path === '') await flip(page, 'toggle-consequential', true);
      const { violations } = await new AxeBuilder({ page }).analyze();
      for (const { id, impact, nodes } of violations) report.push({ path, id, impact, targets: nodes.map((node) => node.target) });
    }
    expect(report).toEqual([]);
  });
}

test('download links point at the published GitHub release assets', async ({ page }) => {
  for (const path of ['', 'docs/', 'install/', 'marketplace/']) {
    await page.goto(base + path);
    const links = await page.getByTestId('downloads').getByRole('link', { name: /^Download / }).all();
    expect(links.length).toBe(6);
    const hrefs = await Promise.all(links.map((link) => link.getAttribute('href')));
    expect(hrefs).toEqual([
      `codex-advisor-full-${identity.publishedRelease}.zip`, `codex-advisor-skill-${identity.publishedRelease}.zip`,
      `codex-advisor-companion-${identity.publishedRelease}.zip`, `codex-advisor-native-${identity.publishedRelease}.zip`,
      `zolqari-agensi-${identity.publishedRelease}.zip`, 'SHA256SUMS',
    ].map((file) => downloadPrefix + file));
  }
  expect(downloadPrefix).toBe('https://github.com/jyothiprajith1323/zolqari/releases/download/v0.2.0/');
});

test('sitemap and robots use the canonical origin', async ({ request }) => {
  const sitemap = await request.get(base + 'sitemap.xml');
  expect(sitemap.ok()).toBe(true);
  const xml = await sitemap.text();
  for (const route of ['', 'docs/', 'playground/', 'install/', 'privacy/']) expect(xml).toContain(`<loc>${home}${route}</loc>`);
  expect(xml).not.toContain('127.0.0.1');
  const robots = await request.get(base + 'robots.txt');
  expect(robots.ok()).toBe(true);
  expect(await robots.text()).toContain(`Sitemap: ${home}sitemap.xml`);
  if (base === '/') expect(home).toBe('https://zolqari.is-a.software/');
});

test('required routes, canonical URLs and static host headers', async ({ page, request }) => {
  const routes = ['', 'playground/', 'docs/', 'install/', 'compatibility/', 'architecture/',
    'changelog/', 'marketplace/', 'privacy/', '404.html'];
  const titles = new Set<string>();
  for (const route of routes) {
    const pageResponse = await page.goto(base + route);
    expect(pageResponse?.ok()).toBe(true);
    await expect(page.locator('h1')).toHaveCount(1);
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', home + route);
    titles.add(await page.title());
  }
  expect(titles.size).toBe(routes.length);
  const headers = await (await request.get(base + '_headers')).text();
  expect(headers).toContain("frame-ancestors 'none'");
  expect(headers).toContain('Strict-Transport-Security: max-age=31536000; includeSubDomains');
  expect(headers).toContain('Cache-Control: public, max-age=31536000, immutable');
});

test('an unknown route returns 404 with a link home', async ({ page, request }) => {
  const missing = await request.get(base + 'missing-test-page/');
  expect(missing.status()).toBe(404);
  const response = await page.goto(base + 'missing-test-page/');
  expect(response?.status()).toBe(404);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Page not found.');
  const homeLink = page.getByRole('link', { name: `Return to ${identity.name}` });
  await expect(homeLink).toHaveAttribute('href', base);
  await homeLink.click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('How much work does this change need?');
});
