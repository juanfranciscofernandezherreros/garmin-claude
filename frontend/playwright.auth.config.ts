import { defineConfig, devices } from '@playwright/test';

// Spec 0106 (T025): la entrada de Amplify (app/), con su propio `next start` y un proveedor de autenticación de mentira
// que arranca la prueba. Sin base, AWS ni correos. Navegador ya instalado, como en playwright.config.ts.
export default defineConfig({
  testDir: './tests/e2e',
  testMatch: ['auth.spec.ts'],
  reporter: 'list',
  timeout: 60_000,
  use: {
    locale: 'es-ES',
    timezoneId: 'Europe/Madrid',
    channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge',
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
});
