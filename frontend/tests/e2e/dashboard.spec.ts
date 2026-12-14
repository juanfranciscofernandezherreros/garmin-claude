import { expect, test } from '@playwright/test';
import { ir, RUTAS, sobrante, vigilar } from './comun';

for (const [nombre, width, height] of [
  ['móvil', 375, 812],
  ['tableta', 768, 1024],
  ['escritorio', 1280, 800],
] as const) {
  for (const tema of ['light', 'dark'] as const) {
    test(`las diez pestañas en ${nombre}, tema ${tema}`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.emulateMedia({ colorScheme: tema });
      const visto = vigilar(page);
      await page.goto('/#/hoy');
      for (const ruta of RUTAS) {
        await ir(page, ruta);
        await expect(page.locator('main')).not.toContainText(/undefined|NaN|\[object/);
        expect(await sobrante(page), `${ruta} se desborda`).toBeLessThanOrEqual(0);
      }
      expect(visto.errores).toEqual([]);
      expect(visto.ajenas).toEqual([]);
    });
  }
}

test('cambiar de pestaña no sincroniza ni vuelve a pedir lo leído', async ({ page }) => {
  const pedidas: string[] = [];
  page.on('request', (r) => {
    if (r.url().includes('/api/v1/')) pedidas.push(`${r.method()} ${new URL(r.url()).pathname}`);
  });
  await page.goto('/#/hoy');
  for (const ruta of RUTAS) await ir(page, ruta);
  for (const unica of ['GET /api/v1/estado', 'GET /api/v1/vistas']) {
    expect(pedidas.filter((p) => p === unica)).toHaveLength(1);
  }
  // La página ya no baja el cuerpo de /dashboard (actividades, detalles y plan): spec 0096, P17
  expect(pedidas.filter((p) => p === 'GET /api/v1/dashboard')).toEqual([]);
  expect(pedidas.filter((p) => !p.startsWith('GET '))).toEqual([]);
});

test('con la base caída hay un error claro', async ({ page }) => {
  await page.goto('/base-caida/#/hoy');
  await expect(page.getByRole('heading', { name: 'La base de datos no está disponible' })).toBeVisible();
});

test('Peso enseña el IMC en su tarjeta y en el historial, sin desbordar a 375 px', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  const visto = vigilar(page);
  await page.goto('/#/peso');
  await expect(page.locator('main p', { hasText: /^IMC$/ })).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'IMC' })).toHaveCount(1);
  expect(await sobrante(page)).toBeLessThanOrEqual(0);
  expect(visto.errores).toEqual([]);
});
