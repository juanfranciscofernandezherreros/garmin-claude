// Una carga de la web desde cero (spec 0096, T011): cuánto tarda en verse el contenido. La lanza arranque.py.
//   node frontend/tests/performance/visible.cjs http://127.0.0.1:PUERTO/
'use strict';
const {MARCAR_CARGA, lanzar, vigilar} = require('./comun.cjs');

(async () => {
  const url = process.argv[2];
  if (!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url || '')) throw new Error('solo una dirección de 127.0.0.1');
  const navegador = await lanzar();
  try {
    const pagina = await navegador.newPage({viewport: {width: 1440, height: 900}});
    const visto = vigilar(pagina);
    await pagina.addInitScript(MARCAR_CARGA);
    const respuesta = pagina.waitForResponse((r) => r.url().includes('/api/v1/vistas') && !r.url().includes('/vistas/actividad') && r.request().method() === 'GET',
      {timeout: 110000});
    await pagina.goto(url, {waitUntil: 'domcontentloaded'});
    const vistas = await respuesta; // desde la 0096/P17 la página ya no baja /dashboard: espera a /vistas
    await pagina.waitForFunction('window.__cargada > 0', null, {timeout: 110000});
    if (vistas.status() !== 200) throw new Error(`las vistas responden ${vistas.status()}`);
    await vistas.finished();
    const medidas = await pagina.evaluate(() => {
      const api = performance.getEntriesByType('resource').find((e) => e.name.includes('/api/v1/vistas'));
      return {visibleMs: window.__cargada, dclMs: performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
        vistasMs: api ? api.duration : null};
    });
    console.log(JSON.stringify({...medidas, errores: visto.errores.length, ajenas: visto.ajenas}));
  } finally {
    await navegador.close();
  }
})().catch((e) => { console.error(String(e).split('\n')[0]); process.exit(1); });
