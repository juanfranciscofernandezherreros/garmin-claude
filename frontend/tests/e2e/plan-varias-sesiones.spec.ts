// Spec 0099 (SC-005 y SC-006): un día con la previsión y dos publicaciones, a 375 px y en escritorio. Datos inventados.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { sobrante, vigilar } from './comun';

type Sesion = { id: string; titulo: string } & Record<string, unknown>;
type Dia = { sesiones: Sesion[]; pendientes: Sesion[]; actividadesIds: number[] };

for (const [ancho, alto] of [
  [1280, 900],
  [375, 812],
] as const) {
  for (const tema of ['light', 'dark'] as const) {
    test(`tres fichas en un día se abren una a una a ${ancho} px, tema ${tema}`, async ({ page }) => {
      await page.setViewportSize({ width: ancho, height: alto });
      await page.emulateMedia({ colorScheme: tema });
      const vigia = vigilar(page);
      let fecha = '';
      await page.route('**/api/v1/vistas', async (ruta) => {
        const respuesta = await ruta.fetch();
        const cuerpo = await respuesta.json();
        const dias = cuerpo.views.planPestana.diasPorFecha as Record<string, Dia>;
        const [f, dia] = Object.entries(dias).find(([, d]) => d.sesiones.length === 1) ?? [];
        if (!f || !dia?.sesiones[0]) throw new Error('las fixtures no traen ningún día con una sesión');
        fecha = f;
        const publicada = (id: string, titulo: string) => ({
          ...dia.sesiones[0],
          id,
          titulo,
          origen: 'publicacion',
          estado: 'programada',
          tipo: null,
          km: null,
          detalleDisponible: true,
          guion: [],
          pasos: [{ tipo: 'interval', fin: 'distance', valor: 400, ritmo: null }],
          cumplimiento: 'sin_asignar',
        });
        dia.sesiones.push(publicada('uno', 'Series publicadas'), publicada('dos', 'Cuestas publicadas'));
        await ruta.fulfill({ json: cuerpo });
      });

      await page.goto('/#/plan');
      await expect(page.getByRole('heading', { name: /Calendario ·/ })).toBeVisible();
      await page.goto(`/#/plan?sesion=${fecha}`);
      const ficha = page.getByRole('dialog');
      await expect(ficha.getByRole('listitem').filter({ hasText: 'publicadas' })).toHaveCount(2);
      for (const titulo of ['Series publicadas', 'Cuestas publicadas']) {
        await ficha.getByRole('button', { name: new RegExp(titulo) }).click();
        await expect(ficha).toContainText('400 m');
        await ficha.getByRole('button', { name: 'Ver todo el día' }).click();
      }
      const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
      expect(r.violations.map((v) => v.id)).toEqual([]);
      expect(await sobrante(page)).toBeLessThanOrEqual(0);
      expect(vigia.errores).toEqual([]);
      expect(vigia.ajenas).toEqual([]);
    });
  }
}
