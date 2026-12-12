import { defineConfig } from '@playwright/test';

const exe = process.env.PW_CHROME_PATH; // optional local Chrome; CI uses Playwright's own Chromium
export default defineConfig({
  testDir: 'tests/e2e', timeout: 60_000, reporter: [['list']],
  use: { baseURL: 'http://localhost:4173/areca-tool/', launchOptions: exe ? { executablePath: exe, args: ['--no-sandbox'] } : {} },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1280, height: 800 } } },
    { name: 'mobile', use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } },
  ],
  webServer: { command: 'npm run preview', url: 'http://localhost:4173/areca-tool/', reuseExistingServer: true, timeout: 60_000 },
});
