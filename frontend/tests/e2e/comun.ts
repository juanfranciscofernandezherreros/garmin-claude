import { expect, type Page } from '@playwright/test';

export const RUTAS = [
  'hoy',
  'resumen',
  'agenda',
  'forma',
  'actividad',
  'plan',
  'articulos',
  'nutricion',
  'notas',
  'peso',
];

// El origen del servidor de fixtures: el puerto puede cambiarse con GARMIN_E2E_PUERTO
const propio = `http://127.0.0.1:${process.env.GARMIN_E2E_PUERTO || 5290}`;

/** Apunta errores de consola y peticiones a cualquier sitio que no sea la propia página. */
export function vigilar(page: Page) {
  const errores: string[] = [];
  const ajenas: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errores.push(m.text());
  });
  page.on('pageerror', (e) => errores.push(String(e)));
  page.on('request', (r) => {
    if (!/^(file:|data:)/.test(r.url()) && new URL(r.url()).origin !== propio) ajenas.push(r.url());
  });
  return { errores, ajenas };
}

export async function ir(page: Page, ruta: string) {
  await page.evaluate((r) => (window.location.hash = `#/${r}`), ruta);
  await expect(page.locator('main [role="status"] .sr-only')).toHaveCount(0);
}

export const sobrante = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
