// Árbol de accesibilidad del navegador (CDP Accessibility.getFullAXTree): lo mismo que recibe un lector de pantalla.
//   node tests/visual/arbol-accesibilidad.mjs [salida.json]     (necesita `npm run build`). DATOS INVENTADOS.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { chromium } from '@playwright/test';

const aqui = import.meta.dirname;
const salida = path.resolve(process.argv[2] ?? path.join(aqui, '../../../specs/0094-diseno-premium/evidencias/arbol-accesibilidad.json'));
const PUERTO = '5296';
const RUTAS = ['hoy', 'resumen', 'agenda', 'forma', 'actividad', 'plan', 'articulos', 'nutricion', 'notas', 'peso'];
const servidor = spawn(process.execPath, [path.join(aqui, '../e2e/servidor.cjs')], { env: { ...process.env, GARMIN_E2E_PUERTO: PUERTO }, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 1500));
const navegador = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge' });
const informe = { navegador: navegador.version(), pestanas: {}, movil: {}, dialogo: null };

const arbol = async (page) => {
  const cdp = await page.context().newCDPSession(page);
  const { nodes } = await cdp.send('Accessibility.getFullAXTree');
  await cdp.detach();
  return nodes.filter((n) => !n.ignored);
};
const val = (n, k) => n.properties?.find((p) => p.name === k)?.value?.value;
const resumir = (nodes) => {
  const rol = (n) => n.role?.value;
  const nombre = (n) => (n.name?.value ?? '').trim();
  const por = (r) => nodes.filter((n) => rol(n) === r);
  const encabezados = por('heading').map((n) => `h${val(n, 'level')} ${nombre(n).slice(0, 40)}`);
  const sinNombre = nodes.filter((n) => ['button', 'link', 'textbox', 'combobox', 'checkbox', 'radio', 'switch', 'slider', 'progressbar', 'img'].includes(rol(n)) && !nombre(n)).map((n) => rol(n));
  return {
    regiones: nodes.filter((n) => ['banner', 'navigation', 'main', 'complementary', 'contentinfo', 'region', 'search', 'form', 'dialog'].includes(rol(n))).map((n) => `${rol(n)}${nombre(n) ? `: ${nombre(n)}` : ''}`),
    encabezados,
    nodosConNombre: nodes.filter((n) => nombre(n)).length,
    botones: por('button').length,
    enlaces: por('link').length,
    imagenes: por('img').map((n) => nombre(n).slice(0, 50)),
    avisos: por('status').length + por('alert').length,
    progresos: por('progressbar').map((n) => `${nombre(n)}=${val(n, 'valuenow') ?? ''}`),
    sinNombre,
  };
};
const abrir = async (page, ruta) => {
  await page.goto(`http://127.0.0.1:${PUERTO}/#/${ruta}`);
  await page.waitForFunction(() => document.querySelector('main') && !document.querySelector('main [role="status"] .sr-only'));
  await page.waitForTimeout(800);
};
try {
  const ctx = await navegador.newContext({ viewport: { width: 1280, height: 800 }, locale: 'es-ES', timezoneId: 'Europe/Madrid' });
  const page = await ctx.newPage();
  for (const r of RUTAS) { await abrir(page, r); informe.pestanas[r] = resumir(await arbol(page)); }
  // Ficha: rol, nombre y que el resto de la página quede oculto al lector
  await abrir(page, 'agenda');
  await page.locator('main button').filter({ hasText: /Plan:/ }).first().click();
  await page.getByRole('dialog').waitFor();
  await page.waitForTimeout(300);
  const nodos = await arbol(page);
  const dlg = nodos.find((n) => n.role?.value === 'dialog');
  informe.dialogo = { nombre: dlg?.name?.value ?? null, modal: val(dlg ?? {}, 'modal') ?? null, ...resumir(nodos), enlacesFueraVisibles: nodos.filter((n) => n.role?.value === 'link').length };
  await ctx.close();
  // Móvil: «Más» expandido y contraído
  const m = await navegador.newContext({ viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true, locale: 'es-ES' });
  const pm = await m.newPage();
  await abrir(pm, 'hoy');
  const botonMas = async () => (await arbol(pm)).filter((n) => n.role?.value === 'button' && /menú/i.test(n.name?.value ?? '')).map((n) => `${n.name.value} expanded=${val(n, 'expanded')}`);
  informe.movil.antes = await botonMas();
  await pm.getByRole('button', { name: 'Abrir el menú' }).click();
  await pm.waitForTimeout(300);
  informe.movil.despues = await botonMas();
  informe.movil.navegaciones = (await arbol(pm)).filter((n) => n.role?.value === 'navigation').map((n) => n.name?.value);
  await m.close();
} finally {
  await navegador.close();
  servidor.kill();
}
writeFileSync(salida, JSON.stringify(informe, null, 1));
console.log(`escrito ${salida}`);
