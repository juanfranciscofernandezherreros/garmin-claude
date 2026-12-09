// Capturas de la web React con los fixtures inventados (spec 0094, T005/T014). DATOS INVENTADOS.
//   node tests/visual/capturar-react.mjs [carpeta] [--tamanos=1672x941,390x844] [--pestanas=hoy,forma] [--temas=dark,light]
// Por defecto: las diez pestañas, los nueve tamaños y los dos temas, en specs/0094-diseno-premium/capturas.
// Hace falta `npm run build` antes. Sale con error si hay errores de consola o scroll horizontal.
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { chromium } from '@playwright/test';

const aqui = import.meta.dirname;
const args = process.argv.slice(2);
const opcion = (n, def) => (args.find((a) => a.startsWith(`--${n}=`)) ?? `--${n}=${def}`).split('=')[1].split(',');
const destino = path.resolve(args.find((a) => !a.startsWith('--')) ?? path.join(aqui, '../../../specs/0094-diseno-premium/capturas'));
const TAMANOS = opcion('tamanos', '1672x941,1920x1080,1440x900,1280x800,1024x768,768x1024,390x844,375x812,360x800');
const TEMAS = opcion('temas', 'dark,light');
const PESTANAS = opcion('pestanas', 'hoy,resumen,agenda,forma,actividad,plan,articulos,nutricion,notas,peso');
const PUERTO = '5291';

mkdirSync(destino, { recursive: true });
const servidor = spawn(process.execPath, [path.join(aqui, '../e2e/servidor.cjs')], {
  env: { ...process.env, GARMIN_E2E_PUERTO: PUERTO },
  stdio: 'ignore',
});
await new Promise((r) => setTimeout(r, 1500));
const navegador = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge' });
const incidencias = [];
try {
  for (const tam of TAMANOS) {
    const [w, h] = tam.split('x').map(Number);
    for (const tema of TEMAS) {
      const ctx = await navegador.newContext({
        viewport: { width: w, height: h },
        locale: 'es-ES',
        timezoneId: 'Europe/Madrid',
        colorScheme: tema,
        reducedMotion: 'reduce',
        isMobile: w < 500,
      });
      const page = await ctx.newPage();
      page.on('pageerror', (e) => incidencias.push(`${tam} ${tema}: ${e.message}`));
      page.on('console', (m) => m.type() === 'error' && incidencias.push(`${tam} ${tema}: ${m.text()}`));
      await page.clock.install({ time: new Date('2026-12-09T10:30:00+01:00') });
      for (const p of PESTANAS) {
        await page.goto(`http://127.0.0.1:${PUERTO}/#/${p}`);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(900);
        if (await page.evaluate((a) => document.documentElement.scrollWidth > a + 1, w))
          incidencias.push(`${p} ${tam} ${tema}: scroll horizontal`);
        await page.screenshot({ path: path.join(destino, `${p}-${tam}-${tema}.png`), fullPage: true, animations: 'disabled' });
      }
      await ctx.close();
    }
  }
} finally {
  await navegador.close();
  servidor.kill();
}
if (incidencias.length) {
  console.error(incidencias.join('\n'));
  process.exit(1);
}
console.log('visual: OK');
