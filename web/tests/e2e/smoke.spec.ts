import { expect, test, type Page } from '@playwright/test';

const card = (page: Page, label: string) => page.locator('.out').filter({ has: page.locator('.label', { hasText: new RegExp(`^${label}$`) }) });
async function openAssumptions(page: Page, testInfo: { project: { name: string } }) {
  if (testInfo.project.name === 'mobile') await page.getByRole('button', { name: 'Assumptions' }).click();
}
async function tab(page: Page, name: string) { await page.getByRole('tab', { name }).click(); }
async function settled(page: Page) { await expect(page.getByRole('status').filter({ hasText: 'Loading' })).toHaveCount(0, { timeout: 20_000 }); }

test.beforeEach(async ({ page }) => {
  const errors: string[] = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  (page as unknown as { errs: string[] }).errs = errors;
  await page.goto('./');
});
test.afterEach(async ({ page }) => { expect((page as unknown as { errs: string[] }).errs).toEqual([]); });

test('defaults: every badge reads "= paper" on every tab, with screenshots', async ({ page }, testInfo) => {
  const shot = (n: string) => page.screenshot({ path: `test-results/screens/${testInfo.project.name}-${n}.png`, fullPage: true });
  for (const [name, key] of [['Pricing', 'pricing'], ['Reserve', 'reserve'], ['Reinsurance', 'reinsurance'], ['Method & sources', 'method']] as const) {
    await tab(page, name);
    await settled(page);
    if (key !== 'method') {
      await expect(page.locator('.badge').first()).toBeVisible();
      const changed = await page.locator('.badge:not(.ok)').allTextContents();
      expect(changed, `${key}: badges not matching the paper`).toEqual([]);
    }
    await shot(key);
  }
});

test('e = 25% gives premium USD 43,680', async ({ page }, info) => {
  await openAssumptions(page, info);
  await page.getByRole('radiogroup', { name: 'Clinical eligibility e' }).getByRole('radio', { name: '25%' }).click();
  await expect(card(page, 'Premium per AI hospital').locator('.val')).toHaveText('USD 43,680');
  await expect(card(page, 'Premium per AI hospital').locator('.badge')).toHaveText('changed');
  await page.screenshot({ path: `test-results/screens/${info.project.name}-pricing-e25.png`, fullPage: true });
});

test('premium at defaults is USD 5,152 and Reserve paper example is USD 0.41M', async ({ page }) => {
  await expect(card(page, 'Premium per AI hospital').locator('.val')).toHaveText('USD 5,152');
  await tab(page, 'Reserve');
  await expect(card(page, 'IBNR').locator('.val')).toHaveText('USD 0.41M');
});

test('reinsurance at e = 25% fails the appetite', async ({ page }, info) => {
  await tab(page, 'Reinsurance');
  await openAssumptions(page, info);
  await page.getByRole('radiogroup', { name: 'Clinical eligibility e' }).getByRole('radio', { name: '25%' }).click();
  await expect(card(page, 'Net VaR₉₉ vs risk appetite').locator('.val.fail')).toBeVisible();
  await page.screenshot({ path: `test-results/screens/${info.project.name}-reinsurance-e25.png`, fullPage: true });
});

test('URL round trip restores the state', async ({ page }, info) => {
  await page.goto('./?e=0.25&k=0.4&att=20&lim=10&tab=reinsurance');
  await expect(page.getByRole('tab', { name: 'Reinsurance' })).toHaveAttribute('aria-selected', 'true');
  await expect(page).toHaveURL(/e=0.25/);
  const url = page.url();
  await page.goto('about:blank'); await page.goto(url);
  await openAssumptions(page, info);
  await expect(page.getByRole('radiogroup', { name: 'Clinical eligibility e' }).getByRole('radio', { name: '25%' })).toHaveAttribute('aria-checked', 'true');
  await expect(page.getByRole('tab', { name: 'Reinsurance' })).toHaveAttribute('aria-selected', 'true');
  await page.goto('./?e=banana&k=99&cp=7');
  await openAssumptions(page, info);
  await expect(page.getByRole('radiogroup', { name: 'Clinical eligibility e' }).getByRole('radio', { name: '2%' })).toHaveAttribute('aria-checked', 'true');
});

test('reset restores paper defaults', async ({ page }) => {
  await page.goto('./?e=0.25&att=20');
  await page.getByRole('button', { name: 'Reset to paper defaults' }).click();
  await expect(page).not.toHaveURL(/e=0.25/);
  await expect(card(page, 'Premium per AI hospital').locator('.val')).toHaveText('USD 5,152');
});
