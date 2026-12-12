// Screenshots for the redesign report: node scripts/screens.mjs <outDir>  (needs `npm run preview` on :4173; PW_CHROME_PATH optional)
import { chromium } from '@playwright/test';
const out = process.argv[2] ?? '../docs/redesign/screens-after';
const base = 'http://localhost:4173/areca-tool/';
const exe = process.env.PW_CHROME_PATH;
const browser = await chromium.launch(exe ? { executablePath: exe, args: ['--no-sandbox'] } : {});
const jobs = [
  ['pricing', 'tab=pricing'], ['reserving', 'tab=reserve'], ['reinsurance', 'tab=reinsurance'], ['method', 'tab=method'],
  ['pricing-e25', 'e=0.25&tab=pricing'], ['reinsurance-e25', 'e=0.25&tab=reinsurance'],
];
for (const [w, h, tag] of [[1440, 900, 'desktop-1440'], [390, 844, 'mobile-390']]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, isMobile: w < 900, hasTouch: w < 900 });
  for (const [name, q] of jobs) {
    const page = await ctx.newPage();
    await page.goto(`${base}?${q}`);
    await page.waitForFunction(() => document.querySelector('h1') && !document.querySelector('h1').textContent.includes('Loading'), null, { timeout: 20000 }).catch(() => {});
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${out}/${tag}-${name}.png`, fullPage: true });
    await page.close();
  }
  await ctx.close();
}
await browser.close();
