// Rendimiento de la web en las diez pestañas (spec 0096, T020–T023). Solo datos inventados y solo 127.0.0.1.
// La lanza backend/tests/performance/auditoria/web.py, que resume las muestras.
//
//   node tests/performance/auditoria.cjs --modo fixtures  --salida F.json [opciones]
//   node tests/performance/auditoria.cjs --modo conectado --salida F.json [opciones]   (AUDITORIA_MARCA en el entorno)
//
// Opciones: --muestras N (10) · --cpu 1|4 · --pestanas a,b · --vistas escritorio,tableta,movil · --temas light,dark
//           --limite ms (30000) por operación
//           --caso base-caida|sin-datos|sin-api  (fixtures: todas las muestras tienen que fallar)
//
// fixtures   servidor propio con las respuestas guardadas de tests/fixtures: mide la web sin base ni API real
// conectado  web en 5180 y API en 5182 sobre la base desechable; antes de abrir el navegador comprueba la marca
// Cada muestra usa un contexto nuevo (sin caché ni preferencias). Un final es contenido pintado y comprobado,
// nunca una espera fija; la pantalla de error cuenta como fallo.
'use strict';
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const net = require('node:net');
const path = require('node:path');
const readline = require('node:readline');
const {LISTA, lanzar, vigilar} = require('./comun.cjs');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const HOY_FIXTURES = '2026-12-08T10:30:00';  // el mismo «hoy» que tests/lib/navegador.cjs
const LIMITE = (() => { const i = process.argv.indexOf('--limite'); return i > 0 ? Number(process.argv[i + 1]) : 30000; })();
const PESTANAS = ['hoy', 'resumen', 'agenda', 'forma', 'actividad', 'plan', 'articulos', 'nutricion', 'notas', 'peso'];
const VISTAS = {
  escritorio: {viewport: {width: 1440, height: 900}},
  tableta: {viewport: {width: 768, height: 1024}, deviceScaleFactor: 2, isMobile: true, hasTouch: true},
  movil: {viewport: {width: 375, height: 812}, deviceScaleFactor: 2, isMobile: true, hasTouch: true},
};
const CON_GRAFICA = ['resumen', 'forma'];
const ERROR = `!!document.querySelector('main [role="alert"] h2')`;

// Pestaña pintada con sus datos: la ruta es la pedida, hay contenido y, donde toca, gráfica
// aria-current lo pone React al pintar la pestaña: la dirección cambia antes y no sirve de final.
const hecha = (p) => `(${LISTA}) && !(${ERROR}) && location.hash.startsWith('#/${p}') &&
  !!document.querySelector('nav a[aria-current="page"][href$="/${p}"]') &&
  document.querySelector('main').innerText.length > 40` +
  (CON_GRAFICA.includes(p) ? ` && !!document.querySelector('main svg path, main canvas')` : '');

// Interacciones de cada pestaña. Las que no están aquí no tienen una representativa: «no aplica».
// accion deja en window.__antes lo que hace falta para saber que ha terminado.
const boton = (texto) => `[...document.querySelectorAll('main button')].find(b => ${texto}.test(b.textContent))`;
const DIALOGO = `(document.querySelector('[role="dialog"]')?.innerText.length ?? 0) > 80`;
const mes = {
  hay: `!![...document.querySelectorAll('button[aria-label^="Mes "]')].find(b => !b.disabled)`,
  accion: `window.__antes = document.querySelector('main').innerText;
    [...document.querySelectorAll('button[aria-label^="Mes "]')].find(b => !b.disabled).click()`,
  fin: `document.querySelector('main').innerText !== window.__antes`,
};
const INTERACCIONES = {
  agenda: {detalle: {hay: `!!${boton('/Plan:/')}`, accion: `${boton('/Plan:/')}.click()`, fin: DIALOGO}},
  actividad: {
    filtro: {hay: `document.querySelectorAll('[aria-label="Tipo de actividad"] button').length > 1`,
      accion: `window.__antes = document.querySelectorAll('[aria-label="Tipo de actividad"] button')[1]; window.__antes.click()`,
      fin: `window.__antes.getAttribute('aria-pressed') === 'true'`},
    detalle: {hay: `!!document.querySelector('main ul li > button')`,
      accion: `document.querySelector('main ul li > button').click()`, fin: DIALOGO},
  },
  plan: {cambioMes: mes},
  nutricion: {cambioMes: mes},
};

const argumento = (n, defecto) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : defecto; };
const lista = (n, validos) => {
  const pedidos = argumento(n, validos.join(',')).split(',');
  const malos = pedidos.filter((x) => !validos.includes(x));
  if (malos.length) throw new Error(`${n}: no existe «${malos[0]}»`);
  return pedidos;
};
const libre = (puerto) => new Promise((ok) => {
  const s = net.createServer().once('error', () => ok(false)).once('listening', () => s.close(() => ok(true)));
  s.listen(puerto, '127.0.0.1');
});

// De la acción a lo pintado, medido dentro de la página
const cronometrar = (accion, fin) => `new Promise((ok, mal) => {
  const t0 = performance.now();
  ${accion};
  const mirar = () => {
    if (${fin}) requestAnimationFrame(() => setTimeout(() => ok(performance.now() - t0), 0));
    else if (performance.now() - t0 > ${LIMITE}) mal(new Error('no termina a tiempo'));
    else setTimeout(mirar, 1);
  };
  mirar();
})`;

// Antes que la página: tema, marca de carga, LCP y desplazamientos (suma simple, sin ventanas de sesión)
const inicio = (pestana, tema, reloj) => `
  localStorage.setItem('theme', '${tema}');
  window.__lcp = null; window.__cls = 0;
  try {
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; })
      .observe({type: 'largest-contentful-paint', buffered: true});
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
      .observe({type: 'layout-shift', buffered: true});
  } catch (e) { window.__lcp = null; window.__cls = null; }
  new MutationObserver((_, o) => {
    if (!document.body) return;
    if (${ERROR}) { window.__fallo = true; o.disconnect(); }
    else if (${hecha(pestana)}) { o.disconnect(); requestAnimationFrame(() => setTimeout(() => { window.__cargada = performance.now(); }, 0)); }
  }).observe(document, {subtree: true, childList: true, attributes: true});
  ${reloj ? `(() => { const R = Date, base = new R('${HOY_FIXTURES}').getTime(), t = R.now(), ya = () => base + R.now() - t;
    Date = class extends R { constructor(...a) { if (a.length) super(...a); else super(ya()); } static now() { return ya(); } }; })();` : ''}`;

async function servidorFixtures() {
  let base = 5280;
  while (!(await libre(base) && await libre(base + 1) && await libre(base + 2) && await libre(base + 3))) base += 4;
  const proceso = spawn(process.env.PYTHON || path.join(ROOT, '.venv', 'Scripts', 'python.exe'),
    ['-B', '-m', 'backend.tests.performance.auditoria.fixtures_web', String(base)],
    {cwd: ROOT, env: {...process.env, PYTHONIOENCODING: 'utf-8',
      PYTHONPATH: [ROOT, path.join(ROOT, 'backend')].join(path.delimiter)}, stdio: ['pipe', 'pipe', 'ignore']});
  await new Promise((ok, mal) => {
    readline.createInterface({input: proceso.stdout}).on('line', (l) => { if (l.startsWith('{"listo"')) ok(); });
    proceso.on('error', mal);
    proceso.on('exit', (c) => mal(new Error(`el servidor de fixtures se ha cerrado (${c})`)));
  });
  return {url: `http://127.0.0.1:${base}/`, puertos: [base, base + 1, base + 2, base + 3, 9],
    cerrar: () => { proceso.stdin.end(); setTimeout(() => proceso.kill(), 800); }};
}

// Solo se mide la instancia desechable: su API tiene que enseñar la marca que acaba de escribir el supervisor
async function instanciaSintetica(marca, api = 'http://127.0.0.1:5182') {
  if (!marca) throw new Error('falta la marca de la instancia: el modo conectado lo lanza web.py');
  const r = await fetch(`${api}/api/v1/notas`, {headers: {'X-Notas': '1'}});
  if (!r.ok || !(await r.text()).includes(marca)) {
    throw new Error('lo que hay en 5182 no es la instancia de la auditoría: no se mide');
  }
  return {url: 'http://127.0.0.1:5180/', puertos: [5180, 5182], cerrar: () => {}};
}

async function muestra(navegador, destino, {pestana, vista, tema, cpu, reloj}, apunta, noAplica) {
  const contexto = await navegador.newContext({...VISTAS[vista], colorScheme: tema, locale: 'es-ES',
    timezoneId: 'Europe/Madrid'});
  let fase = 'carga';
  try {
    const pagina = await contexto.newPage();
    pagina.setDefaultTimeout(LIMITE);
    const visto = vigilar(pagina);
    let ajenas = 0;
    pagina.on('request', (r) => {
      const m = /^http:\/\/127\.0\.0\.1:(\d+)/.exec(r.url());
      if (m && !destino.puertos.includes(Number(m[1]))) ajenas++;
    });
    const cdp = await contexto.newCDPSession(pagina);
    await cdp.send('Network.enable');
    await cdp.send('Performance.enable');
    if (cpu > 1) await cdp.send('Emulation.setCPUThrottlingRate', {rate: cpu});
    const metodos = new Map();
    let peticiones = 0, api = 0, bytes = 0;
    cdp.on('Network.requestWillBeSent', (e) => {
      if (e.request.method === 'OPTIONS') return;
      metodos.set(e.requestId, true);
      peticiones++;
      if (e.request.url.includes('/api/v1/')) api++;
    });
    cdp.on('Network.loadingFinished', (e) => { if (metodos.has(e.requestId)) bytes += e.encodedDataLength; });

    // 1. Carga directa de la pestaña, desde cero
    await pagina.addInitScript(inicio(pestana, tema, reloj));
    await pagina.goto(`${destino.url}#/${pestana}`, {waitUntil: 'domcontentloaded'});
    await pagina.waitForFunction('window.__cargada > 0 || window.__fallo', null, {timeout: LIMITE});
    if (await pagina.evaluate('!!window.__fallo')) throw new Error('la página enseña un error');
    await pagina.waitForLoadState('networkidle');  // solo para cerrar la cuenta de bytes y el LCP
    const m = await pagina.evaluate(() => ({carga: window.__cargada, lcp: window.__lcp, cls: window.__cls,
      dcl: performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
      tema: document.documentElement.dataset.theme, sobra: document.documentElement.scrollWidth - window.innerWidth,
      graficas: document.querySelectorAll('main [role="img"], main canvas').length}));
    if (m.tema !== tema) throw new Error('el tema no se ha aplicado');
    apunta('carga', {cargaVisible: [m.carga, 'ms'], dcl: [m.dcl, 'ms'], peticiones: [peticiones, 'peticiones'],
      peticionesApi: [api, 'peticiones'], transferido: [bytes, 'bytes'], lcp: [m.lcp, 'ms'], cls: [m.cls, 'puntuación'],
      desbordeHorizontal: [Math.max(0, m.sobra), 'px'], graficas: [m.graficas, 'gráficas']});
    await cdp.send('HeapProfiler.collectGarbage');
    const metricas = Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map((x) => [x.name, x.value]));
    apunta('carga', {memoriaJsTrasGc: [metricas.JSHeapUsedSize, 'bytes'],
      nodosDom: [await pagina.evaluate(() => document.getElementsByTagName('*').length), 'elementos']});

    // 2. Navegación desde Hoy (desde Resumen, si la pestaña es Hoy), ya con los datos en memoria
    fase = 'navegacion';
    const origen = pestana === 'hoy' ? 'resumen' : 'hoy';
    const ir = (p) => `document.querySelector('nav#secciones a[href$="/${p}"]').click()`;
    await pagina.evaluate(cronometrar(ir(origen), hecha(origen)));
    apunta('navegacion', {latencia: [await pagina.evaluate(cronometrar(ir(pestana), hecha(pestana))), 'ms']});

    // 3. Interacciones propias de la pestaña
    for (const [nombre, i] of Object.entries(INTERACCIONES[pestana] || {})) {
      fase = nombre;
      if (!await pagina.evaluate(i.hay)) { noAplica(nombre, 'los datos no ofrecen ese control'); continue; }
      apunta(nombre, {latencia: [await pagina.evaluate(cronometrar(i.accion, i.fin)), 'ms']});
      if (await pagina.locator('[role="dialog"]').count()) {
        await pagina.keyboard.press('Escape');
        await pagina.waitForFunction(`!document.querySelector('[role="dialog"]')`);
      }
    }
    fase = 'consola';
    if (visto.errores.length) throw new Error('errores en la consola');
    if (visto.ajenas || ajenas) throw new Error('la página ha pedido algo fuera de la instancia');
  } catch (e) {
    e.fase = fase;
    throw e;
  } finally {
    await contexto.close();
  }
}

// Sin direcciones ni textos de la página: solo qué clase de fallo es
const categoria = (e) => /enseña un error|tema no se ha|errores en la consola|fuera de la instancia/.exec(e.message)?.[0]
  ?? (/Timeout|a tiempo/.test(e.message) ? 'no termina a tiempo' : e.name);

async function main() {
  const modo = argumento('--modo');
  if (!['fixtures', 'conectado'].includes(modo)) throw new Error('--modo fixtures o conectado');
  const salida = argumento('--salida');
  if (!salida) throw new Error('falta --salida');
  const muestras = Number(argumento('--muestras', '10'));
  const cpu = Number(argumento('--cpu', '1'));
  const caso = argumento('--caso');
  if (caso && (modo !== 'fixtures' || !['base-caida', 'sin-datos', 'sin-api'].includes(caso))) {
    throw new Error(`--caso: no existe «${caso}»`);
  }
  const combos = [];
  for (const vista of lista('--vistas', Object.keys(VISTAS))) {
    for (const tema of lista('--temas', ['light', 'dark'])) {
      for (const pestana of lista('--pestanas', PESTANAS)) combos.push({pestana, vista, tema, cpu, reloj: modo === 'fixtures'});
    }
  }
  const destino = modo === 'fixtures' ? await servidorFixtures() : await instanciaSintetica(process.env.AUDITORIA_MARCA);
  if (caso) destino.url += `${caso}/`;
  const escenarios = new Map();
  const de = (combo, accion) => {
    const id = `web.${modo}.${combo.vista}-${combo.tema}-cpu${combo.cpu}.${combo.pestana}.${accion}`;
    if (!escenarios.has(id)) {
      escenarios.set(id, {scenario_id: id, condiciones: {modo, pestana: combo.pestana, accion, vista: combo.vista,
        tema: combo.tema, cpu: combo.cpu}, muestras: {}, errores: {}});
    }
    return escenarios.get(id);
  };
  let navegador, fallos = 0, version;
  try {
    navegador = await lanzar();
    version = navegador.version();
    // Por rondas: así el ruido del equipo se reparte entre todas las combinaciones
    for (let ronda = 0; ronda < muestras; ronda++) {
      for (const combo of combos) {
        const apunta = (accion, valores) => {
          const e = de(combo, accion);
          for (const [nombre, [valor, unidad]] of Object.entries(valores)) {
            e.muestras[nombre] ||= {unidad, valores: []};
            if (typeof valor === 'number' && Number.isFinite(valor)) e.muestras[nombre].valores.push(valor);
          }
        };
        const noAplica = (accion, motivo) => { de(combo, accion).noAplica = motivo; };
        try {
          await muestra(navegador, destino, combo, apunta, noAplica);
        } catch (e) {
          fallos++;
          const x = de(combo, e.fase || 'carga');
          const c = categoria(e);
          x.errores[c] = (x.errores[c] || 0) + 1;
        }
      }
      console.log(`  ${modo} cpu×${cpu}: ronda ${ronda + 1}/${muestras} (${combos.length} combinaciones, ${fallos} fallos)`);
    }
  } finally {
    if (navegador) await navegador.close();
    destino.cerrar();
  }
  fs.writeFileSync(salida, JSON.stringify({navegador: `Edge ${version}`, node: process.version, modo, cpu, muestras,
    combinaciones: combos.length, fallos, escenarios: [...escenarios.values()]}), 'utf8');
}

main().catch((e) => { console.error(String(e.message || e).split('\n')[0]); process.exit(1); });
