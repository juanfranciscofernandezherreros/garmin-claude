// Rendimiento de la web con los fixtures inventados (spec 0093, T005; SC-007). Se repite igual tras cada fase.
//
//   node frontend/tests/performance/benchmark.cjs [--react] [--json fichero] [--build "orden de compilación"]
// --react: la web nueva; sin ello, la anterior. Para compararlas, se alternan en la misma sesión.
//
// Cinco ejecuciones de cada flujo en un navegador sin ventana y con la caché desactivada; se compara la mediana.
// Mide hasta que lo pedido está en la página y pintado, no un tiempo de espera fijo.
// --build: orden que compila la interfaz; por defecto, el montaje de hoy (frontend/ensamblar.py).
'use strict';
const {execSync} = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {conNavegador, espera, ROOT, PYTHON, REACT, LISTA} = require('../lib/navegador.cjs');

const VECES = 5;
const FRENO_CPU = 4;  // como un móvil modesto: tiempos más largos y menos sensibles al ruido del equipo
const argumento = (n) => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
const mediana = (v) => [...v].sort((a, b) => a - b)[Math.floor(v.length / 2)];
const redondo = (v) => Math.round(v * 10) / 10;

// Lo que depende de la interfaz que se mide. Al migrar se cambia SOLO esto: qué se pulsa y cuándo está hecho
const FLUJOS_ANTERIOR = {
  cambioPestana: {preparar: null, accion: `document.querySelector('#tabs > button[data-t="rs"]').click()`,
    hecho: `(()=>{const e=document.querySelector('#rs');return !e.hidden&&e.innerText.length>100&&!!e.querySelector('svg')})()`},
  grafica: {preparar: null, accion: `document.querySelector('#tabs > button[data-t="rd"]').click()`,
    hecho: `(()=>{const e=document.querySelector('#rd');return !e.hidden&&e.querySelectorAll('svg path, svg rect').length>10})()`},
  filtrado: {preparar: {accion: `document.querySelector('#tabs > button[data-t="ls"]').click()`,
                        hecho: `document.querySelectorAll('#ls .act').length === 5`},
    accion: `document.querySelector('.chip[data-t="strength_training"]').click()`,
    hecho: `document.querySelectorAll('#ls .act').length === 1`},
};

const pulsar = (ruta) => `document.querySelector('nav#secciones a[href$="/${ruta}"]').click()`;
const enRuta = (ruta, condicion) => `(()=>{const e=document.querySelector('main');return location.hash.startsWith('#/${ruta}')&&${condicion}})()`;
const FILAS = `document.querySelectorAll('main ul li > button').length`;
const FLUJOS_REACT = {
  cambioPestana: {preparar: null, accion: pulsar('resumen'), hecho: enRuta('resumen', `e.innerText.length>100&&!!e.querySelector('svg')`)},
  grafica: {preparar: null, accion: pulsar('forma'), hecho: enRuta('forma', `e.querySelectorAll('svg path, svg rect').length>10`)},
  filtrado: {preparar: {accion: pulsar('actividad'), hecho: enRuta('actividad', `${FILAS}===5`)},
    accion: `[...document.querySelectorAll('[aria-label="Tipo de actividad"] button')].find(b=>/fuerza/i.test(b.textContent)).click()`,
    hecho: `${FILAS}===1`},
};
const FLUJOS = REACT ? FLUJOS_REACT : FLUJOS_ANTERIOR;
const RECORRIDO = REACT
  ? ['hoy', 'resumen', 'agenda', 'forma', 'actividad', 'plan', 'articulos', 'nutricion', 'notas', 'peso'].map(pulsar)
  : ['hoy', 'rs', 'ag', 'rd', 'ls', 'pl', 'ar', 'nu', 'no', 'ps'].map(t => `document.querySelector('#tabs > button[data-t="${t}"]').click()`);

// De la acción a lo pintado, medido dentro de la página
const cronometrar = (accion, hecho) => `new Promise((ok, mal) => {
  const t0 = performance.now();
  ${accion};
  const mirar = () => {
    if (${hecho}) requestAnimationFrame(() => setTimeout(() => ok(performance.now() - t0), 0));
    else if (performance.now() - t0 > 10000) mal(new Error('no termina'));
    else setTimeout(mirar, 1);
  };
  mirar();
})`;

function compilar(orden) {
  const salida = fs.mkdtempSync(path.join(os.tmpdir(), 'garmin-claude-build-'));
  const montar = `"${PYTHON}" -c "import sys;sys.path.insert(0,'.');from frontend import ensamblar;ensamblar.construir_dist(r'${salida}')"`;
  const tiempos = [];
  try {
    for (let i = 0; i < VECES; i++) {
      const t0 = process.hrtime.bigint();
      execSync(orden || montar, {cwd: ROOT, stdio: 'ignore'});
      tiempos.push(Number(process.hrtime.bigint() - t0) / 1e6);
    }
  } finally {
    fs.rmSync(salida, {recursive: true, force: true});
  }
  return tiempos;
}

async function trabajo({cdp, evaluar, hasta, abrir, errores, oyentes, version}) {
  const medidas = {};
  const apunta = (nombre, valor) => (medidas[nombre] ||= []).push(valor);
  let peticiones = 0, bytes = 0, api = 0;
  oyentes.add(m => {
    if (m.method === 'Network.requestWillBeSent' && m.params.request.method !== 'OPTIONS') {
      peticiones++;
      if (m.params.request.url.includes('/api/v1/')) api++;
    }
    if (m.method === 'Network.loadingFinished') bytes += m.params.encodedDataLength;
  });
  await cdp('Network.setCacheDisabled', {cacheDisabled: true});
  const movil = {width: 375, height: 812, deviceScaleFactor: 2, mobile: true};

  await cdp('Emulation.setCPUThrottlingRate', {rate: FRENO_CPU});

  // El arranque del navegador y de los servidores queda fuera de la primera medida
  await cdp('Emulation.setDeviceMetricsOverride', movil);
  await abrir('');
  for (let i = 0; i < VECES; i++) {
    await cdp('Page.navigate', {url: 'about:blank'});
    await espera(300);
    peticiones = bytes = api = 0;
    await abrir('');
    await espera(500);
    // arranque: hasta que el documento está leído, antes de tener los datos
    apunta('arranqueMs', await evaluar(`performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd`));
    apunta('peticionesCarga', peticiones);
    apunta('peticionesApiCarga', api);
    apunta('bytesCarga', bytes);
  }
  // carga: desde la navegación hasta que la página dice que ya tiene sus datos pintados
  const marca = await cdp('Page.addScriptToEvaluateOnNewDocument', {source:
    `new MutationObserver((_,o)=>{if(document.body&&(${LISTA})){requestAnimationFrame(()=>setTimeout(()=>{window.__cargada=performance.now()},0));o.disconnect()}})
      .observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['data-lista']})`});
  for (let i = 0; i < VECES; i++) {
    await cdp('Page.navigate', {url: 'about:blank'});
    await espera(300);
    await abrir('', 'window.__cargada > 0');
    apunta('cargaMs', await evaluar('window.__cargada'));
  }
  await cdp('Page.removeScriptToEvaluateOnNewDocument', {identifier: marca.identifier});

  for (const [nombre, flujo] of Object.entries(FLUJOS)) {
    for (let i = 0; i < VECES; i++) {
      await abrir('');
      await espera(300);
      if (flujo.preparar) {
        await evaluar(flujo.preparar.accion);
        await hasta(flujo.preparar.hecho);
        await espera(600);
      }
      peticiones = 0;
      apunta(`${nombre}Ms`, await evaluar(cronometrar(flujo.accion, flujo.hecho)));
      await espera(500);
      apunta(`peticiones_${nombre}`, peticiones);
    }
  }

  // Memoria de JavaScript en vista de móvil, después de recorrer las diez pestañas y recoger basura
  for (let i = 0; i < VECES; i++) {
    await abrir('');
    for (const accion of RECORRIDO) {
      await evaluar(accion);
      await espera(200);
    }
    await espera(500);
    await cdp('HeapProfiler.collectGarbage');
    const {metrics} = await cdp('Performance.getMetrics');
    apunta('memoriaMovilBytes', metrics.find(m => m.name === 'JSHeapUsedSize').value);
    apunta('nodosDom', metrics.find(m => m.name === 'Nodes').value);
  }
  medidas.compilacionMs = compilar(argumento('--build') || (REACT ? 'npm --prefix frontend run build' : null));

  const resultado = {
    fecha: new Date().toISOString().slice(0, 10), navegador: version, node: process.version,
    sistema: `${os.type()} ${os.release()}`, procesador: os.cpus()[0].model.trim(), veces: VECES,
    vista: 'móvil 375x812', frenoCpu: FRENO_CPU, errores,
    medianas: Object.fromEntries(Object.entries(medidas).map(([k, v]) => [k, redondo(mediana(v))])),
    medidas: Object.fromEntries(Object.entries(medidas).map(([k, v]) => [k, v.map(redondo)])),
  };
  if (argumento('--json')) fs.writeFileSync(argumento('--json'), JSON.stringify(resultado, null, 1) + '\n', 'utf8');
  console.log(`${version} · ${resultado.sistema} · ${VECES} ejecuciones`);
  for (const [k, v] of Object.entries(resultado.medianas)) {
    console.log(`  ${k.padEnd(28)} ${String(v).padStart(12)}   [${resultado.medidas[k].join(' ')}]`);
  }
  errores.forEach(e => console.log('  ERROR ' + e));
  console.log(errores.length ? `rendimiento: ${errores.length} error(es)` : 'rendimiento: OK');
  return errores.length ? 1 : 0;
}

conNavegador(trabajo).then(c => process.exit(c)).catch(e => { console.log('  ERROR ' + e.message); process.exit(1); });
