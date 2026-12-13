import { expect, test, type Page } from '@playwright/test';

const val = (page: Page, id: string) => page.getByTestId(id);
async function toChapter(page: Page, id: string) {
  await page.evaluate((i) => document.getElementById(i)?.scrollIntoView(), id);
  await page.waitForTimeout(400);
}
/** Clicks an eligibility option in the dock (desktop) or in the Assumptions sheet (phone). */
async function setE(page: Page, label: string, phone: boolean) {
  await toChapter(page, 'price');
  if (phone) {
    await page.getByRole('button', { name: 'Assumptions' }).click();
    await page.getByRole('dialog').getByRole('radiogroup', { name: 'Clinical eligibility e' }).getByRole('radio', { name: label }).click();
    await page.getByRole('button', { name: 'Done' }).click();
  } else {
    await page.getByRole('radiogroup', { name: 'Clinical eligibility e' }).first().getByRole('radio', { name: label }).click();
  }
}
const isPhone = (info: { project: { name: string } }) => info.project.name === 'mobile';

test.beforeEach(async ({ page }) => {
  const errors: string[] = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  (page as unknown as { errs: string[] }).errs = errors;
  await page.goto('./');
});
test.afterEach(async ({ page }) => { expect((page as unknown as { errs: string[] }).errs).toEqual([]); });

test('defaults: every figure matches the paper, with screenshots', async ({ page }, info) => {
  for (const id of ['price', 'reserve', 'reinsure']) await toChapter(page, id);
  await expect(page.getByTestId('status')).toHaveAttribute('data-status', 'paper', { timeout: 20_000 });
  await expect(page.getByTestId('status')).toHaveAttribute('data-mismatch', '');
  await expect(val(page, 'premium')).toHaveAttribute('data-value', 'USD 5,152');
  await expect(val(page, 'ibnr')).toHaveAttribute('data-value', 'USD 0.41M');
  await expect(val(page, 'var99')).toHaveAttribute('data-value', 'USD 17.0M');
  await expect(page.getByTestId('verdict')).toContainText('Within');
  for (const id of ['top', 'price', 'reserve', 'reinsure']) {
    await toChapter(page, id); await page.waitForTimeout(1600);
    await page.screenshot({ path: `test-results/screens/${info.project.name}-${id}.png` });
  }
});

test('e = 25% gives premium USD 43,680 and fails the appetite', async ({ page }, info) => {
  await setE(page, '25%', isPhone(info));
  await expect(val(page, 'premium')).toHaveAttribute('data-value', 'USD 43,680');
  await expect(page.getByTestId('status')).toHaveAttribute('data-status', 'custom');
  await toChapter(page, 'reinsure');
  await expect(page.getByTestId('verdict')).toContainText('Over');
  await page.waitForTimeout(1600);
  await page.screenshot({ path: `test-results/screens/${info.project.name}-reinsure-e25.png` });
});

test('URL round trip restores the state', async ({ page }, info) => {
  await page.goto('./?e=0.25&k=0.4&att=20&lim=10');
  await expect(page).toHaveURL(/e=0.25/);
  await expect(val(page, 'premium')).toHaveAttribute('data-value', /USD 4\d,\d{3}/);
  const url = page.url();
  await page.goto('about:blank'); await page.goto(url);
  await toChapter(page, 'price');
  if (isPhone(info)) await page.getByRole('button', { name: 'Assumptions' }).click();
  const scope = isPhone(info) ? page.getByRole('dialog') : page;
  await expect(scope.getByRole('radiogroup', { name: 'Clinical eligibility e' }).first().getByRole('radio', { name: '25%' })).toHaveAttribute('aria-checked', 'true');
  await page.goto('./?e=banana&k=99&cp=7');
  await expect(val(page, 'premium')).toHaveAttribute('data-value', 'USD 5,152');
});

test('old ?tab= links still land on the chapter', async ({ page }) => {
  await page.goto('./?tab=reinsurance');
  await page.waitForTimeout(800);
  const top = await page.evaluate(() => document.getElementById('reinsure')!.getBoundingClientRect().top);
  expect(Math.abs(top)).toBeLessThan(200);
});

test('reset restores paper defaults', async ({ page }) => {
  await page.goto('./?e=0.25&att=20');
  await toChapter(page, 'price');
  await page.getByRole('button', { name: 'Reset to paper defaults' }).click();
  await expect(page).not.toHaveURL(/e=0.25/);
  await expect(val(page, 'premium')).toHaveAttribute('data-value', 'USD 5,152');
});

test('choosing a cover in the Reinsure chapter updates the 1-in-100 loss', async ({ page }) => {
  await toChapter(page, 'reinsure');
  await page.getByRole('radiogroup', { name: 'Aggregate cover options' }).getByRole('radio', { name: /No cover/ }).click();
  await expect(val(page, 'var99')).toHaveAttribute('data-value', 'USD 21.2M');
  await expect(page.getByTestId('verdict')).toContainText('Over');
});
