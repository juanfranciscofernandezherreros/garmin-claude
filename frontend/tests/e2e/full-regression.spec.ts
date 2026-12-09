// Spec 0093 (T056): recorrido completo con datos inventados. El HTML sin conexión está en offline-file.spec.ts.
import { expect, test } from '@playwright/test';
import { ir, RUTAS, sobrante, vigilar } from './comun';

for (const ancho of [320, 375, 768, 1280]) {
  for (const tema of ['light', 'dark'] as const) {
    test(`diez pestañas a ${ancho} px en tema ${tema}: contenido, sin errores y sin desbordar`, async ({ page }) => {
      await page.setViewportSize({ width: ancho, height: 800 });
      await page.emulateMedia({ colorScheme: tema });
      const visto = vigilar(page);
      await page.goto('/#/hoy');
      for (const ruta of RUTAS) {
        await ir(page, ruta);
        expect((await page.locator('main').innerText()).length, `${ruta} sin contenido`).toBeGreaterThan(80);
        expect(await sobrante(page), `${ruta} se desborda`).toBeLessThanOrEqual(0);
      }
      expect(visto.errores).toEqual([]);
      expect(visto.ajenas).toEqual([]);
    });
  }
}

test('con datos parciales o vacíos ninguna pestaña se rompe', async ({ page }) => {
  await page.route('**/api/v1/notas', (r) => r.fulfill({ json: { items: [] } }));
  await page.route('**/api/v1/comidas', (r) => r.fulfill({ json: { items: [] } }));
  await page.route('**/api/v1/vistas', async (r) => {
    const cuerpo = await (await r.fetch()).json();
    for (const k of ['zapatillas', 'estado', 'equilibrio', 'umbral', 'vo2', 'pred']) cuerpo.views.forma[k] = null;
    await r.fulfill({ json: cuerpo });
  });
  const visto = vigilar(page);
  await page.goto('/#/hoy');
  for (const ruta of RUTAS) {
    await ir(page, ruta);
    expect((await page.locator('main').innerText()).length, `${ruta} sin contenido`).toBeGreaterThan(40);
  }
  expect(visto.errores).toEqual([]);
});

test('sin base, el error es claro; al volver, «Reintentar» recupera la página', async ({ page }) => {
  let caida = true;
  await page.route(/\/api\/v1\/(dashboard|vistas)$/, (r) =>
    caida
      ? r.fulfill({ status: 503, json: { code: 'sin_base', message: 'No se puede conectar con la base local.' } })
      : r.fallback(),
  );
  await page.goto('/#/hoy');
  await expect(page.getByRole('alert').first()).toContainText('No se puede conectar con la base local.');
  caida = false;
  await page.getByRole('button', { name: 'Reintentar' }).first().click();
  await expect(page.getByRole('alert')).toHaveCount(0);
});

test('sin programa local, lo dice', async ({ page }) => {
  await page.route('**/api/v1/**', (r) => r.abort('connectionrefused'));
  await page.goto('/#/hoy');
  await expect(page.getByRole('alert').first()).toBeVisible();
  await expect(page.getByRole('button', { name: 'Reintentar' }).first()).toBeVisible();
});

for (const [codigo, mensaje] of [
  [400, 'Texto demasiado largo.'],
  [409, 'Ha cambiado mientras tanto.'],
] as const) {
  test(`un ${codigo} al guardar se dice y no se pierde lo escrito`, async ({ page }) => {
    await page.route('**/api/v1/notas', (r) =>
      r.request().method() === 'POST'
        ? r.fulfill({ status: codigo, json: { code: codigo === 409 ? 'conflicto' : 'regla', message: mensaje } })
        : r.fallback(),
    );
    await page.goto('/#/notas');
    await page.getByLabel('Texto de la nota').fill('Borrador inventado');
    await page.getByRole('button', { name: 'Añadir nota' }).click();
    await expect(page.getByRole('alert')).toContainText(mensaje);
    await expect(page.getByLabel('Texto de la nota')).toHaveValue('Borrador inventado');
  });
}
