import { expect, test } from '@playwright/test';

test('el menú del móvil se abre con teclado, Escape lo cierra y devuelve el foco', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto('/#/hoy');
  const boton = page.getByRole('button', { name: 'Abrir el menú' });
  await boton.focus();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('link', { name: 'Peso' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('link', { name: 'Peso' })).toBeHidden();
  await expect(boton).toBeFocused();
});

test('se puede saltar al contenido con el teclado', async ({ page }) => {
  await page.goto('/#/hoy');
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Saltar al contenido' })).toBeFocused();
});

test('la ficha atrapa el foco y al cerrarla se vuelve a la lista', async ({ page }) => {
  await page.goto('/#/actividad');
  await page.locator('main ul li > button').first().click();
  const ficha = page.getByRole('dialog');
  await expect(ficha).toBeVisible();
  for (let i = 0; i < 5; i++) await page.keyboard.press('Tab');
  expect(await page.evaluate(() => !!document.activeElement?.closest('[role="dialog"]'))).toBe(true);
  await page.goBack();
  await expect(ficha).toBeHidden();
});
