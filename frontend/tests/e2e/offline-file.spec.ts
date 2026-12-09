// El HTML sin conexión abierto como fichero. Necesita «npm run build:offline». Datos inventados.
import { expect, test } from '@playwright/test';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { empaquetar } from '../../scripts/pack-offline.mjs';
import { ir, RUTAS, sobrante, vigilar } from './comun';

const raiz = path.resolve(import.meta.dirname, '..', '..');
const leer = (ruta: string) => readFileSync(path.join(raiz, ruta), 'utf8');
const fixture = (n: string) => JSON.parse(leer(`tests/fixtures/completo/${n}.json`)).cuerpo;

function generar(destino: string) {
  const assets = path.join(raiz, 'dist-offline', 'assets');
  const uno = (ext: string) => leer(`dist-offline/assets/${readdirSync(assets).find((n) => n.endsWith(ext))}`);
  const html = empaquetar({
    html: leer('dist-offline/index.html'),
    js: uno('.js'),
    css: uno('.css'),
    snapshot: { dashboard: fixture('dashboard'), vistas: fixture('vistas') },
  });
  writeFileSync(destino, html, 'utf8');
}

test('file://: diez pestañas, sin peticiones, sin errores y sin escrituras', async ({ page }, info) => {
  test.slow();
  expect(existsSync(path.join(raiz, 'dist-offline', 'index.html')), 'falta npm run build:offline').toBe(true);
  const destino = info.outputPath('offline.html');
  generar(destino);
  await page.setViewportSize({ width: 375, height: 812 });
  await page.context().setOffline(true);
  const visto = vigilar(page);
  await page.goto(pathToFileURL(destino).href);
  await expect(
    page
      .locator('main')
      .getByText(/sin conexión/i)
      .first(),
  ).toBeVisible();
  await expect(page.getByText(/datos guardados el 08\/12\/2026/)).toBeVisible();
  for (const ruta of RUTAS) {
    await ir(page, ruta);
    expect(await sobrante(page), `${ruta} se desborda`).toBeLessThanOrEqual(0);
  }
  await ir(page, 'forma');
  await expect(page.locator('main [role="img"] svg path').first()).toBeAttached();
  await ir(page, 'notas');
  await expect(page.getByText('Requiere conexión')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Añadir nota' })).toHaveCount(0);
  await ir(page, 'actividad');
  await expect(page.getByRole('button', { name: /Requiere conexión/ })).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Sincronizar con Garmin' })).toHaveCount(0);
  for (const width of [375, 768, 1280]) {
    for (const colorScheme of ['light', 'dark'] as const) {
      await page.setViewportSize({ width, height: 812 });
      await page.emulateMedia({ colorScheme });
      for (const ruta of RUTAS) {
        await ir(page, ruta);
        expect(await sobrante(page), `${ruta} a ${width} px, ${colorScheme}`).toBeLessThanOrEqual(0);
      }
    }
  }
  await page.setViewportSize({ width: 375, height: 812 });
  await page.emulateMedia({ colorScheme: 'light' });
  // GARMIN_EVIDENCIA=carpeta guarda la captura y el registro (datos inventados)
  const evidencia = process.env.GARMIN_EVIDENCIA;
  if (evidencia) {
    await ir(page, 'hoy');
    await page.screenshot({ path: path.join(evidencia, 'offline-us4-movil.png') });
    console.log(JSON.stringify({ errores: visto.errores, peticionesAjenas: visto.ajenas, pestanas: RUTAS.length }));
  }
  expect(visto.errores).toEqual([]);
  expect(visto.ajenas).toEqual([]);
});
