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
  // El calendario llega hasta el primer mes con algo, también actividades anteriores al plan (spec 0099)
  const anterior = page.getByRole('button', { name: 'Mes anterior' });
  for (let i = 0; i < 24 && (await anterior.isEnabled()); i++) await anterior.click();
  await expect(anterior).toBeDisabled();
  await expect(titulo).toContainText('agosto de 2026');
  expect(visto.errores).toEqual([]);
});
