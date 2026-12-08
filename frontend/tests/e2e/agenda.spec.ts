import { expect, test } from '@playwright/test';
import { vigilar } from './comun';

test('de la agenda a la sesión del plan y vuelta, y de un mes a otro en el calendario', async ({ page }) => {
  const visto = vigilar(page);
  await page.goto('/#/agenda');
  await page.getByRole('button', { name: /Plan:/ }).first().click();
  await expect(page.getByRole('dialog')).toContainText('Qué hacer');
  await page.getByRole('button', { name: 'Volver' }).click();
  await expect(page.getByRole('dialog')).toBeHidden();

  await page.goto('/#/plan');
  const titulo = page.getByRole('heading', { name: /Calendario ·/ });
  const antes = await titulo.textContent();
  await page.getByRole('button', { name: 'Mes anterior' }).click();
  await expect(titulo).not.toHaveText(antes ?? '');
  await expect(page.getByRole('button', { name: 'Mes anterior' })).toBeDisabled();
  expect(visto.errores).toEqual([]);
});
