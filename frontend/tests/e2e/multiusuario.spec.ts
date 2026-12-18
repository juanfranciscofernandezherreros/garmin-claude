// Spec 0106 (T035): una cuenta nueva en el panel (servidor de fixtures en /nueva/) y la cuenta con datos, en el mismo
// navegador, sin que la una vea lo de la otra. Escritorio y 375 px, sin errores ni desbordes. DATOS INVENTADOS.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { sobrante, vigilar } from './comun';

for (const ancho of [1280, 375]) {
  test(`cuenta nueva: cómo empezar y borrador propio a ${ancho} px`, async ({ page }) => {
    const { errores, ajenas } = vigilar(page);
    await page.setExtraHTTPHeaders({ 'x-e2e-borrador': `${test.info().testId}-${test.info().retry}` });
    await page.setViewportSize({ width: ancho, height: 900 });
    await page.goto('/nueva/index.html#/hoy');
    await expect(page.getByRole('heading', { name: 'Crea tu planificación' })).toBeVisible();
    await expect(page.getByText('La conexión con Garmin no está disponible para tu cuenta.')).toBeVisible();
    await expect(page.getByRole('button', { name: /Sincronizar/ })).toHaveCount(0);
    expect(await sobrante(page)).toBeLessThanOrEqual(0);
    expect((await new AxeBuilder({ page }).include('main').analyze()).violations.map((v) => v.id)).toEqual([]);
    await expect(page.getByText('El borrador está vacío.')).toBeVisible();
    await page.getByLabel('Clave').fill('media');
    await page.getByLabel('Datos (JSON)').fill('{"nombre": "Carrera inventada"}');
    await page.getByRole('button', { name: 'Guardar en el borrador' }).click();
    await expect(page.getByRole('list', { name: 'Entradas del borrador' })).toContainText('Carreras · media');
    await page.getByRole('checkbox').check();
    await page.getByRole('button', { name: 'Publicar el plan' }).click();
    await expect(page.getByText('El borrador no está completo: no se ha publicado nada.')).toBeVisible();
    for (const ruta of ['resumen', 'plan']) {
      await page.goto(`/nueva/index.html#/${ruta}`);
      await expect(page.getByRole('heading', { name: 'Crea tu planificación' })).toBeVisible();
    }
    // Spec 0106 (P6): sin plan, Actividad, Peso y Seguimiento funcionan con lo suyo y avisan de lo que falta
    for (const [ruta, propio] of [
      ['actividad', page.getByText('Todavía no hay actividades.')],
      ['peso', page.getByText('Aún no hay mediciones de la báscula.')],
      ['seguimiento', page.getByRole('button', { name: 'Guardar' })],
    ] as const) {
      await page.goto(`/nueva/index.html#/${ruta}`);
      await expect(page.getByRole('status').filter({ hasText: 'Todavía no tienes plan' })).toBeVisible();
      await expect(propio).toBeVisible();
      await expect(page.getByRole('heading', { name: 'Crea tu planificación' })).toHaveCount(0);
      expect(await sobrante(page)).toBeLessThanOrEqual(0);
    }
    // Los 404 (aún no hay borrador) y 400 (publicación rechazada) son respuestas esperadas de la API, no fallos
    expect(errores.filter((e) => !/status of (404|400)/.test(e))).toEqual([]);
    expect(ajenas).toEqual([]);
  });
}

test('la cuenta con datos y la nueva no comparten nada en el navegador', async ({ page }) => {
  await page.goto('/index.html#/hoy');
  await expect(page.getByRole('heading', { name: 'Crea tu planificación' })).toHaveCount(0);
  await page.goto('/nueva/index.html#/hoy');
  await expect(page.getByRole('heading', { name: 'Crea tu planificación' })).toBeVisible();
  // Solo la preferencia de tema: ningún dato de cuenta en el almacenamiento del navegador
  expect(await page.evaluate(() => [Object.keys(localStorage), sessionStorage.length])).toEqual([['theme'], 0]);
});

for (const tema of ['light', 'dark']) {
  test(`cuenta nueva y mi cuenta en tema ${tema}, sin problemas de accesibilidad`, async ({ page }) => {
    await page.addInitScript((t) => localStorage.setItem('theme', t), tema);
    for (const ruta of ['hoy', 'cuenta']) {
      await page.goto(`/nueva/index.html#/${ruta}`);
      await expect(page.locator('main h2').first()).toBeVisible();
      expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe(tema);
      expect((await new AxeBuilder({ page }).include('main').analyze()).violations.map((v) => v.id)).toEqual([]);
    }
  });
}

test('una cuenta sin Garmin conectado ve un aviso, no errores de conexión', async ({ page }) => {
  const errores: string[] = [];
  page.on('pageerror', (e) => errores.push(e.message));
  for (const ruta of ['hoy', 'actividad', 'peso']) {
    await page.goto(`/sin-garmin/index.html#/${ruta}`);
    await expect(page.getByRole('heading', { name: 'Tu cuenta todavía no está conectada a Garmin' })).toBeVisible();
    await expect(page.getByRole('alert').filter({ hasText: /.+/ })).toHaveCount(0);
    await expect(page.getByText('No se han podido leer los datos')).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Reintentar' })).toHaveCount(0);
    expect(await sobrante(page)).toBeLessThanOrEqual(0);
  }
  expect(errores).toEqual([]);
});
