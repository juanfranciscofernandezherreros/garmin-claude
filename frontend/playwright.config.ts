import { defineConfig, devices } from '@playwright/test';

// Navegador ya instalado (no se descarga ninguno) y servidor de fixtures inventados: ni Garmin ni la base.
export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:5290',
    locale: 'es-ES',
    timezoneId: 'Europe/Madrid',
    channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge',
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: {
    command: 'node tests/e2e/servidor.cjs',
    url: 'http://127.0.0.1:5290',
    reuseExistingServer: false,
  },
});
