// Spec 0094 (T034, T038): tema automático, claro u oscuro; cambio inmediato y preferencia que se conserva.
import { expect, test } from '@playwright/test';

const fondo = (page: import('@playwright/test').Page) =>
  page.evaluate(() => getComputedStyle(document.body).backgroundColor);

test('el tema automático sigue al sistema y el botón alterna claro y oscuro al instante', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' });
  await page.goto('/#/hoy');
  await expect(page.locator('html')).not.toHaveAttribute('data-theme', /.+/);
  const oscuroAuto = await fondo(page);
  await page.getByRole('button', { name: /Cambiar tema/ }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  expect(await fondo(page)).not.toBe(oscuroAuto);
  await page.getByRole('button', { name: /Cambiar tema/ }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  expect(await fondo(page)).toBe(oscuroAuto);
});

test('la preferencia se conserva al navegar y al recargar', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' });
  await page.goto('/#/hoy');
  await page.getByRole('button', { name: /Cambiar tema/ }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await page.getByRole('link', { name: 'Agenda' }).first().click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await expect(page.getByRole('button', { name: /ahora claro/ })).toBeVisible();
});
