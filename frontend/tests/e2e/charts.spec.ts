// Spec 0093 (T034, T036, T066): cada gráfica se dibuja y tiene su tabla. Con GARMIN_CAPTURAS=carpeta se guardan
// capturas de las pestañas y de la ficha. DATOS INVENTADOS.
import { expect, test, type Locator, type Page } from '@playwright/test';
import path from 'node:path';
import { ir, RUTAS, vigilar } from './comun';

const CAPTURAS = process.env.GARMIN_CAPTURAS;

async function dibujadas(zona: Locator, donde: string) {
  // ECharts se carga bajo demanda: se deja un margen antes de contar las gráficas de la vista
  await zona.page().waitForTimeout(500);
  const graficas = zona.locator('[role="img"][aria-label][style]');
  const cuantas = await graficas.count();
  for (let i = 0; i < cuantas; i++) {
    const grafica = graficas.nth(i);
    if (!(await grafica.isVisible())) continue;
    await expect(grafica.locator('svg path').first(), `${donde}: gráfica ${i} sin dibujar`).toBeAttached();
  }
  expect(await zona.getByText('Ver datos en tabla').count(), `${donde}: falta una tabla`).toBeGreaterThanOrEqual(
    cuantas,
  );
  return cuantas;
}

const capturar = (page: Page, nombre: string) =>
  CAPTURAS &&
  page.screenshot({
    path: path.join(CAPTURAS, `${nombre}.jpg`),
    type: 'jpeg',
    quality: 55,
    fullPage: true,
    animations: 'disabled',
  });

for (const [tamano, ancho] of [
  ['movil', 375],
  ['tableta', 768],
  ['escritorio', 1280],
] as const) {
  for (const [tema, nombreTema] of [
    ['light', 'claro'],
    ['dark', 'oscuro'],
  ] as const) {
    test(`gráficas de todas las pestañas y de la ficha, ${tamano} ${nombreTema}`, async ({ page }) => {
      test.slow();
      await page.setViewportSize({ width: ancho, height: 800 });
      await page.emulateMedia({ colorScheme: tema, reducedMotion: 'reduce' });
      const visto = vigilar(page);
      await page.goto('/#/hoy');
      const total: Record<string, number> = {};
      for (const ruta of RUTAS) {
        await ir(page, ruta);
        total[ruta] = await dibujadas(page.locator('main'), ruta);
        await capturar(page, `${ruta}-${tamano}-${nombreTema}`);
      }
      await page.goto('/#/actividad?actividad=1001');
      const ficha = page.getByRole('dialog');
      await expect(ficha).toBeVisible();
      total.ficha = await dibujadas(ficha, 'ficha');
      await capturar(page, `ficha-actividad-${tamano}-${nombreTema}`);
      for (const conGraficas of ['resumen', 'forma', 'nutricion', 'peso', 'ficha'])
        expect(total[conGraficas], `${conGraficas} sin gráficas`).toBeGreaterThan(0);
      expect(visto.errores).toEqual([]);
    });
  }
}
