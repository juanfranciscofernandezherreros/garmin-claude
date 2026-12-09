// Revisión de accesibilidad con el navegador real y los fixtures inventados (spec 0094, T040).
//   node tests/visual/revision-accesibilidad.mjs [salida.json]     (necesita `npm run build`)
// Mide lo que un lector de pantalla y el teclado ven en cada pestaña: encabezados, regiones, nombres accesibles,
// recorrido con Tab y foco visible, gráficas, diálogo, formularios, movimiento reducido, reflujo a 320 px y
// objetivos táctiles. NO sustituye a un lector de pantalla real (NVDA o Narrador). DATOS INVENTADOS.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { chromium } from '@playwright/test';

const aqui = import.meta.dirname;
const salida = path.resolve(process.argv[2] ?? path.join(aqui, '../../../specs/0094-diseno-premium/evidencias/accesibilidad-datos.json'));
const PUERTO = '5294';
const RUTAS = ['hoy', 'resumen', 'agenda', 'forma', 'actividad', 'plan', 'articulos', 'nutricion', 'notas', 'peso'];
const url = (r) => `http://127.0.0.1:${PUERTO}/#/${r}`;

const servidor = spawn(process.execPath, [path.join(aqui, '../e2e/servidor.cjs')], { env: { ...process.env, GARMIN_E2E_PUERTO: PUERTO }, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 1500));
const navegador = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL ?? 'msedge' });
const informe = { navegador: navegador.version(), fecha: new Date().toISOString().slice(0, 10), pestanas: {}, dialogo: null, reflujo320: {}, tactil375: {} };

const nuevaPagina = async (ancho, alto, extra = {}) => {
  const ctx = await navegador.newContext({ viewport: { width: ancho, height: alto }, locale: 'es-ES', timezoneId: 'Europe/Madrid', ...extra });
  return { ctx, page: await ctx.newPage() };
};
const abrir = async (page, ruta) => {
  await page.goto(url(ruta));
  await page.waitForFunction(() => document.querySelector('main') && !document.querySelector('main [role="status"] .sr-only'));
  await page.waitForTimeout(700);
};

const medirPestana = (page) =>
  page.evaluate(() => {
    const visible = (e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
    const nombre = (e) => {
      const l = e.getAttribute('aria-labelledby');
      if (l) return l.split(' ').map((i) => document.getElementById(i)?.textContent ?? '').join(' ').trim();
      return (e.getAttribute('aria-label') || e.labels?.[0]?.textContent || e.textContent || e.getAttribute('title') || e.getAttribute('alt') || '').trim();
    };
    const encabezados = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(visible).map((h) => Number(h.tagName[1]));
    const saltos = encabezados.filter((n, i) => i > 0 && n - encabezados[i - 1] > 1).length;
    const interactivos = [...document.querySelectorAll('a[href],button,input,select,textarea,summary,[role="button"],[tabindex="0"]')].filter(visible);
    const sinNombre = interactivos.filter((e) => !nombre(e)).map((e) => e.outerHTML.slice(0, 90));
    const graficas = [...document.querySelectorAll('[role="img"][aria-label][style]')].filter(visible);
    const graficasSinTabla = graficas.filter((g) => !g.parentElement?.parentElement?.textContent?.includes('Ver datos en tabla') && !g.closest('section,article,div[class]')?.textContent?.includes('Ver datos en tabla')).length;
    const campos = [...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(visible);
    const camposSinEtiqueta = campos.filter((c) => !nombre(c)).length;
    return {
      h1: document.querySelectorAll('h1').length,
      encabezados: encabezados.join(''),
      saltosDeNivel: saltos,
      regiones: { main: document.querySelectorAll('main').length, nav: [...document.querySelectorAll('nav')].map((n) => n.getAttribute('aria-label')), aside: document.querySelectorAll('aside').length },
      idioma: document.documentElement.lang,
      interactivos: interactivos.length,
      sinNombre,
      graficas: graficas.length,
      graficasSinTabla,
      campos: campos.length,
      camposSinEtiqueta,
      imagenesSinAlt: [...document.querySelectorAll('img:not([alt])')].length,
    };
  });

const recorridoTab = async (page) => {
  await page.evaluate(() => { document.activeElement?.blur(); window.scrollTo(0, 0); });
  const visitados = [];
  let repetidas = 0;
  for (let i = 0; i < 70; i++) {
    await page.keyboard.press('Tab');
    const f = await page.evaluate(() => {
      const e = document.activeElement;
      if (!e || e === document.body) return null;
      const cs = getComputedStyle(e);
      const conAnillo = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) || (cs.boxShadow !== 'none' && /rgb/.test(cs.boxShadow));
      const b = e.getBoundingClientRect();
      return { tag: e.tagName, nombre: (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 30), anillo: conAnillo, enPantalla: b.width > 0 && b.height > 0 };
    });
    if (!f) break;
    const ultimo = visitados.at(-1);
    if (ultimo && ultimo.clave === `${f.tag}|${f.nombre}`) {
      // Un campo de fecha reparte el foco entre día, mes y año: es el mismo control, que se da por bueno si muestra el anillo en alguna parada
      repetidas++;
      ultimo.anillo = ultimo.anillo || f.anillo;
      if (repetidas > 6) break;
      continue;
    }
    repetidas = 0;
    visitados.push({ clave: `${f.tag}|${f.nombre}`, ...f });
  }
  const sinFoco = visitados.filter((v) => !v.anillo).length;
  return { paradas: visitados.length, sinAnilloDeFoco: sinFoco, sinAnillo: visitados.filter((v) => !v.anillo).map((v) => v.clave).slice(0, 5) };
};

try {
  for (const tema of ['light', 'dark']) {
    const { ctx, page } = await nuevaPagina(1280, 800, { colorScheme: tema });
    for (const ruta of RUTAS) {
      await abrir(page, ruta);
      const medida = await medirPestana(page);
      const tab = await recorridoTab(page);
      informe.pestanas[`${ruta}-${tema}`] = { ...medida, tab };
    }
    await ctx.close();
  }

  // Movimiento reducido: ninguna animación ni transición en marcha
  {
    const { ctx, page } = await nuevaPagina(1280, 800, { reducedMotion: 'reduce' });
    await abrir(page, 'hoy');
    informe.movimientoReducido = await page.evaluate(() => ({ animacionesActivas: document.getAnimations().length, reglaGlobal: [...document.styleSheets].some((h) => { try { return [...h.cssRules].some((r) => r.conditionText?.includes('prefers-reduced-motion')); } catch { return false; } }) }));
    await ctx.close();
  }

  // Diálogo: se abre con el teclado, recibe el foco, Escape lo cierra y devuelve el foco
  {
    const { ctx, page } = await nuevaPagina(1280, 800);
    await abrir(page, 'agenda');
    const boton = page.locator('main button').filter({ hasText: /Plan:/ }).first();
    await boton.focus();
    await page.keyboard.press('Enter');
    const dlg = page.getByRole('dialog');
    await dlg.waitFor();
    const dentro = await page.evaluate(() => !!document.activeElement?.closest('[role="dialog"]'));
    const modal = await dlg.getAttribute('aria-modal');
    const nombre = (await dlg.getAttribute('aria-label')) ?? (await dlg.getAttribute('aria-labelledby'));
    let atrapado = true;
    for (let i = 0; i < 40; i++) { await page.keyboard.press('Tab'); if (!(await page.evaluate(() => !!document.activeElement?.closest('[role="dialog"]')))) { atrapado = false; break; } }
    await page.keyboard.press('Escape');
    await dlg.waitFor({ state: 'hidden' });
    const devuelto = await page.evaluate(() => document.activeElement?.tagName === 'BUTTON' && !!document.activeElement.closest('main'));
    informe.dialogo = { focoDentroAlAbrir: dentro, ariaModal: modal, tieneNombre: !!nombre, tabNoSaleDelDialogo: atrapado, escapeCierra: true, focoDevueltoAlBoton: devuelto };
    await ctx.close();
  }

  // Reflujo a 320 px (WCAG 1.4.10) y objetivos táctiles a 375 px
  {
    const { ctx, page } = await nuevaPagina(320, 700);
    for (const ruta of RUTAS) { await abrir(page, ruta); informe.reflujo320[ruta] = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth); }
    await ctx.close();
    const t = await nuevaPagina(375, 812, { isMobile: true, hasTouch: true });
    for (const ruta of RUTAS) {
      await abrir(t.page, ruta);
      informe.tactil375[ruta] = await t.page.evaluate(() => [...document.querySelectorAll('a[href],button,input,select,textarea,summary')].filter((e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && (b.height < 24 || b.width < 24) && !e.closest('.sr-only'); }).map((e) => `${e.tagName} ${(e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 28)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`));
    }
    await t.ctx.close();
  }
} finally {
  await navegador.close();
  servidor.kill();
}
writeFileSync(salida, JSON.stringify(informe, null, 1));
console.log(`escrito ${salida}`);
