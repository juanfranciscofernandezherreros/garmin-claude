import { expect, test } from '@playwright/test';
import { vigilar } from './comun';
import comparacion from '../fixtures/completo/comparacion.json' with { type: 'json' };

test('compara dos carreras con el resultado de la API y ofrece copiarlo', async ({ page }) => {
  const visto = vigilar(page);
  await page.goto('/#/actividad');
  await page.getByRole('button', { name: 'Comparar entrenamientos' }).click();
  const carreras = page.getByRole('checkbox').filter({ hasText: 'Carrera' });
  await carreras.nth(0).click();
  await carreras.nth(1).click();
  const peticion = page.waitForRequest(/\/api\/v1\/comparacion\?a=\d+&b=\d+/);
  await page.getByRole('button', { name: 'Comparar', exact: true }).click();
  await peticion;
  const ficha = page.getByRole('dialog');
  for (const frase of comparacion.cuerpo.resumen) await expect(ficha.getByText(frase).first()).toBeVisible();
  await expect(ficha.getByRole('button', { name: 'Copiar para Claude' })).toBeVisible();
  expect(visto.errores).toEqual([]);
});

test('cada gráfica de la ficha tiene su tabla de datos y su nombre', async ({ page }) => {
  await page.goto('/#/actividad?actividad=1001');
  const ficha = page.getByRole('dialog');
  const graficas = ficha.locator('[role="img"][aria-label]');
  await expect(graficas.first()).toBeVisible();
  const cuantas = await graficas.count();
  await expect(ficha.getByText('Ver datos en tabla')).toHaveCount(cuantas);
  await ficha.getByText('Ver datos en tabla').first().click();
  await expect(ficha.getByRole('table').first()).toBeVisible();
});
