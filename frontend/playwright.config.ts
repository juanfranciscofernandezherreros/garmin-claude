import { defineConfig, devices } from '@playwright/test';

// El puerto se puede cambiar con GARMIN_E2E_PUERTO (el mismo que lee servidor.cjs) si el 5290 está ocupado.
const puerto = Number(process.env.GARMIN_E2E_PUERTO || 5290);

// Navegador ya instalado (no se descarga ninguno) y servidor de fixtures inventados: ni Garmin ni la base.
export default defineConfig({
  testDir: './tests/e2e',
  testIgnore: ['auth.spec.ts'], // spec 0106: la entrada de Amplify va con playwright.auth.config.ts
  fullyParallel: true,
  reporter: 'list',
  use: {
    baseURL: `http://127.0.0.1:${puerto}`,
    locale: 'es-ES',
    timezoneId: 'Europe/Madrid',
    channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge',
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: {
    command: 'node tests/e2e/servidor.cjs',
    url: `http://127.0.0.1:${puerto}`,
    reuseExistingServer: false,
  },
});
