// axe (WCAG 2.2 A y AA) en las diez pestañas, claro y oscuro.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { ir, RUTAS } from './comun';

for (const tema of ['light', 'dark'] as const) {
  test(`sin infracciones de axe, tema ${tema}`, async ({ page }) => {
    test.slow(); // veinte análisis de axe: con todo en paralelo pasa de 30 s
    await page.emulateMedia({ colorScheme: tema, reducedMotion: 'reduce' });
    await page.goto('/#/hoy');
    const fallos: string[] = [];
    for (const ruta of RUTAS) {
      await ir(page, ruta);
      const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
      fallos.push(...r.violations.map((v) => `${ruta}: ${v.id} (${v.nodes.length}) ${v.nodes[0]?.html.slice(0, 120)}`));
    }
    expect(fallos).toEqual([]);
  });
}
