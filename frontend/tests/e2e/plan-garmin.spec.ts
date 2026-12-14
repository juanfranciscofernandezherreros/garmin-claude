// Spec 0100 (T032): en PLAN, pendientes e inciertos a menos de tres acciones, sin scroll horizontal y accesible.
// La API está simulada en el navegador: ni backend ni Garmin. Datos inventados.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { ir, sobrante, vigilar } from './comun';

const INCIERTA = {
  id: '11111111-1111-4111-8111-111111111111',
  diferenciaId: null,
  accion: 'crear',
  direccion: 'a_garmin',
  estado: 'incierta',
  fecha: '2099-03-02',
  titulo: 'Series inventadas con un nombre bastante largo para comprobar que no desborda la pantalla',
  resultado: 'No se sabe si Garmin lo ha aplicado.',
  creadaEn: '2099-03-01T10:00:00Z',
  confirmadaEn: '2099-03-01T10:00:00Z',
  actualizadaEn: '2099-03-01T10:00:00Z',
};

for (const ancho of [1280, 375]) {
  test(`plan y Garmin a ${ancho} px`, async ({ page }) => {
    const { errores, ajenas } = vigilar(page);
    await page.route('**/api/v1/plan-garmin/estado', (r) =>
      r.fulfill({ json: { descarga: null, comparacion: null, pendientes: 0, conflictos: 0, inciertas: 1 } }),
    );
    await page.route('**/api/v1/plan-garmin/operaciones', (r) => r.fulfill({ json: { operaciones: [INCIERTA] } }));
    await page.setViewportSize({ width: ancho, height: 800 });
    await page.goto('/');
    await ir(page, 'plan');

    await page.getByRole('link', { name: 'Resultados inciertos: 1' }).click();
    await expect(page.getByRole('button', { name: 'Comprobar en Garmin' })).toBeVisible();
    await expect(page).toHaveURL(/#\/plan$/);
    expect(await sobrante(page)).toBeLessThanOrEqual(0);
    const { violations } = await new AxeBuilder({ page }).include('#garmin-historial').analyze();
    expect(violations).toEqual([]);
    expect(errores).toEqual([]);
    expect(ajenas).toEqual([]);
  });
}
