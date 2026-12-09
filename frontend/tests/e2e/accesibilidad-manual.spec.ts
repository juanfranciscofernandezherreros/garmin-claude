// Spec 0094 (A-01): lo que la revisión manual de accesibilidad encontró queda cubierto por pruebas. DATOS INVENTADOS.
import { expect, test } from '@playwright/test';
import { ir, RUTAS } from './comun';

test('cada pestaña tiene un h1 y los encabezados no se saltan niveles', async ({ page }) => {
  await page.goto('/#/hoy');
  for (const ruta of RUTAS) {
    await ir(page, ruta);
    const niveles = await page.evaluate(() =>
      Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6'))
        .filter((h) => h.getBoundingClientRect().width > 0)
        .map((h) => Number(h.tagName[1])),
    );
    expect(
      niveles.filter((n) => n === 1),
      `${ruta}: un solo h1`,
    ).toHaveLength(1);
    const saltos = niveles.filter((n, i) => i > 0 && n - (niveles[i - 1] ?? 0) > 1);
    expect(saltos, `${ruta}: saltos de nivel`).toEqual([]);
  }
});

test('la ficha es modal, recibe el foco, Escape la cierra y el foco vuelve a la página', async ({ page }) => {
  await page.goto('/#/agenda');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  const boton = page.locator('main button').filter({ hasText: /Plan:/ }).first();
  await boton.focus();
  await page.keyboard.press('Enter');
  const ficha = page.getByRole('dialog');
  await expect(ficha).toBeVisible();
  await expect(ficha).toHaveAttribute('aria-modal', 'true');
  expect(await page.evaluate(() => !!document.activeElement?.closest('[role="dialog"]'))).toBe(true);
  await page.keyboard.press('Escape');
  await expect(ficha).toBeHidden();
  expect(await page.evaluate(() => document.activeElement !== document.body)).toBe(true);
});
