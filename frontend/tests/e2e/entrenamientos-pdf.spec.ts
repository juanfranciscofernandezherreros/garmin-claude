// Spec 0098: cargar un PDF, elegir las series del miércoles, cancelar, confirmar una vez y errores de Garmin.
// La API del PDF está simulada en el navegador: ni backend, ni Ollama ni Garmin. Datos inventados.
import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';
import { ir, sobrante, vigilar } from './comun';

const SESIONES = [
  {
    id: '11111111-1111-4111-8111-111111111111',
    nombre: 'Rodaje',
    fecha: '2099-01-05',
    destacada: false,
    pasos: [{ tipo: 'interval', fin: 'time', valor: 2400, ritmo: null }],
  },
  {
    id: '22222222-2222-4222-8222-222222222222',
    nombre: 'Series',
    fecha: '2099-01-07',
    destacada: true,
    pasos: [
      {
        tipo: 'repeat',
        repeticiones: 6,
        pasos: [
          { tipo: 'interval', fin: 'distance', valor: 400, ritmo: null },
          { tipo: 'recovery', fin: 'time', valor: 90, ritmo: null },
        ],
      },
    ],
  },
].map((s) => ({ ...s, deporte: 'carrera', avisos: [], publicable: true, compatible: true }));

const PDF = { name: 'mes-inventado.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 inventado') };

/** Simula las rutas y apunta cada publicación (leer las pendientes no es publicar). `estado` es lo que «contesta Garmin». */
async function simular(page: Page, estado = 'programado') {
  const publicaciones: { clave: string; cuerpo: unknown }[] = [];
  await page.route('**/api/v1/entrenamientos-pdf/interpretar', (ruta) =>
    ruta.fulfill({
      json: {
        importacionId: '33333333-3333-4333-8333-333333333333',
        expiraEn: '2099-01-01T00:00:00Z',
        sesiones: SESIONES,
      },
    }),
  );
  await page.route('**/api/v1/entrenamientos-pdf/publicaciones', (ruta) => {
    const peticion = ruta.request();
    if (peticion.method() === 'GET') return ruta.fulfill({ json: { pendientes: [] } });
    publicaciones.push({ clave: peticion.headers()['idempotency-key'] ?? '', cuerpo: peticion.postDataJSON() });
    return ruta.fulfill({
      json: {
        idempotencyKey: publicaciones.at(-1)?.clave,
        estado,
        fechaProgramada: '2099-01-07',
        mensaje: `Mensaje inventado: ${estado}.`,
      },
    });
  });
  return publicaciones;
}

async function elegirSeries(page: Page) {
  await page.goto('/');
  await ir(page, 'entrenamientos');
  await page.getByLabel('PDF del mes').setInputFiles(PDF);
  await page.getByRole('button', { name: 'Leer PDF' }).click();
  await expect(page.getByRole('article')).toHaveCount(2);
  await page.getByRole('button', { name: /^Revisar Series/ }).click();
  await expect(page.getByRole('heading', { name: 'Revisar antes de crear' })).toBeFocused();
}

test('revisar, cancelar sin escribir y confirmar una sola sesión', async ({ page }) => {
  const vigia = vigilar(page);
  const publicaciones = await simular(page);
  await elegirSeries(page);
  await page.getByLabel('Nombre').fill('Series revisadas');
  await page.getByRole('button', { name: 'Crear en Garmin' }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Cancelar' }).click();
  expect(publicaciones).toHaveLength(0);

  await page.getByRole('button', { name: 'Crear en Garmin' }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Sí, crear' }).dblclick();
  await expect(page.getByRole('main').getByRole('status')).toContainText('Creado y programado');
  await expect(page.getByRole('button', { name: 'Crear en Garmin' })).toBeDisabled();
  expect(publicaciones).toHaveLength(1);
  expect(publicaciones[0]?.cuerpo).toMatchObject({
    sesionId: SESIONES[1]?.id,
    confirmada: true,
    entrenamiento: { nombre: 'Series revisadas', fecha: '2099-01-07' },
  });
  expect(vigia.errores).toEqual([]);
  expect(vigia.ajenas).toEqual([]);
});

for (const [estado, titulo] of [
  ['fallido', 'No se ha creado'],
  ['creado_sin_programar', 'Creado, sin programar'],
  ['resultado_desconocido', 'Resultado desconocido'],
] as const) {
  test(`Garmin simulado responde ${estado}`, async ({ page }) => {
    const publicaciones = await simular(page, estado);
    await elegirSeries(page);
    await page.getByRole('button', { name: 'Crear en Garmin' }).click();
    await page.getByRole('dialog').getByRole('button', { name: 'Sí, crear' }).click();
    await expect(page.getByRole('main').getByRole('status')).toContainText(titulo);
    await expect(page.getByText('Creado y programado')).toHaveCount(0);
    expect(publicaciones).toHaveLength(1);
  });
}

for (const [ancho, alto] of [
  [1280, 900],
  [375, 812],
] as const) {
  for (const tema of ['light', 'dark'] as const) {
    test(`axe y sin desbordar a ${ancho} px, tema ${tema}`, async ({ page }) => {
      await page.setViewportSize({ width: ancho, height: alto });
      await page.emulateMedia({ colorScheme: tema });
      const vigia = vigilar(page);
      await simular(page);
      const revisar = async (nombre: string) => {
        const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
        expect(r.violations.map((v) => `${nombre}: ${v.id}`)).toEqual([]);
        expect(await sobrante(page)).toBeLessThanOrEqual(0);
      };
      await page.goto('/');
      await ir(page, 'entrenamientos');
      await page.getByLabel('PDF del mes').setInputFiles(PDF);
      await page.getByRole('button', { name: 'Leer PDF' }).click();
      await expect(page.getByRole('article')).toHaveCount(2);
      await revisar('lista');
      await page.getByRole('button', { name: /^Revisar Series/ }).click();
      await revisar('revisión');
      await page.getByRole('button', { name: 'Crear en Garmin' }).click();
      await expect(page.getByRole('dialog')).toBeVisible();
      await revisar('confirmación');
      expect(vigia.errores).toEqual([]);
    });
  }
}

test('se puede llegar a crear solo con el teclado', async ({ page }) => {
  const publicaciones = await simular(page);
  await elegirSeries(page);
  await page.getByRole('button', { name: 'Crear en Garmin' }).focus();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  expect(publicaciones).toHaveLength(0);
});
