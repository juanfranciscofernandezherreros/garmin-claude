import { expect, test } from '@playwright/test';
import { vigilar } from './comun';

test('crear, editar y borrar una nota sin dejar su texto en la consola ni en la dirección', async ({ page }) => {
  const secreto = 'Apunte inventado 4711';
  const consola: string[] = [];
  const direcciones: string[] = [];
  page.on('console', (m) => consola.push(m.text()));
  page.on('request', (r) => direcciones.push(r.url()));
  const visto = vigilar(page);
  await page.goto('/#/notas');
  await page.getByLabel('Texto de la nota').fill(secreto);
  await page.getByRole('button', { name: 'Añadir nota' }).click();
  const fila = page.locator('main li', { hasText: 'Apunte inventado' });
  await expect(fila).toHaveCount(1);
  await fila.getByRole('button', { name: 'Editar' }).click();
  await page.getByRole('textbox', { name: 'Texto de la nota' }).nth(1).fill(`${secreto} corregido`);
  await page.getByRole('button', { name: 'Guardar' }).click();
  await expect(page.getByText(`${secreto} corregido`)).toBeVisible();
  await fila.getByRole('button', { name: 'Borrar' }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Borrar' }).click();
  await expect(fila).toHaveCount(0);
  expect(consola.join('\n')).not.toContain('inventado');
  expect(direcciones.join('\n')).not.toContain('inventado');
  expect(visto.errores).toEqual([]);
});

test('si guardar falla, lo dice y conserva lo escrito', async ({ page }) => {
  await page.route('**/api/v1/notas', (ruta) =>
    ruta.request().method() === 'POST'
      ? ruta.fulfill({ status: 503, json: { code: 'sin_base', message: 'No se puede conectar con la base local.' } })
      : ruta.fallback(),
  );
  await page.goto('/#/notas');
  await page.getByLabel('Texto de la nota').fill('Borrador inventado');
  await page.getByRole('button', { name: 'Añadir nota' }).click();
  await expect(page.getByRole('alert')).toContainText('No se ha guardado.');
  await expect(page.getByLabel('Texto de la nota')).toHaveValue('Borrador inventado');
});
