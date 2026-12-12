// Lo común de la auditoría de rendimiento de la web (spec 0096): navegador sin ventana, con perfil temporal y sin
// salida a la red, y las condiciones de «ya está pintado». Usa el Playwright del proyecto y el Edge instalado.
'use strict';
const {chromium} = require('@playwright/test');

// Cuándo está la página con sus datos pintados (el mismo criterio que tests/lib/navegador.cjs) y sin pantalla de error
const LISTA = `!!document.querySelector('main h2') && !document.querySelector('main [role="status"] .sr-only')`;

// Ningún nombre se resuelve: solo funciona 127.0.0.1
const lanzar = () => chromium.launch({
  channel: process.env.PLAYWRIGHT_CHANNEL || 'msedge',
  args: ['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1', '--disable-background-networking',
    '--disable-component-update', '--disable-sync', '--no-first-run'],
});

// Apunta errores de la página y cualquier petición que no vaya a 127.0.0.1
function vigilar(pagina) {
  const visto = {errores: [], ajenas: 0};
  pagina.on('console', (m) => { if (m.type() === 'error') visto.errores.push(m.text().slice(0, 160)); });
  pagina.on('pageerror', (e) => visto.errores.push(String(e).split('\n')[0].slice(0, 160)));
  pagina.on('request', (r) => { if (!/^(data:|blob:|about:|http:\/\/127\.0\.0\.1:)/.test(r.url())) visto.ajenas++; });
  return visto;
}

// Pone window.__cargada = ms desde la navegación cuando los datos están pintados
const MARCAR_CARGA = `new MutationObserver((_, o) => { if (document.body && (${LISTA})) {
  requestAnimationFrame(() => setTimeout(() => { window.__cargada = performance.now(); }, 0)); o.disconnect(); } })
  .observe(document, {subtree: true, childList: true, attributes: true});`;

module.exports = {LISTA, MARCAR_CARGA, lanzar, vigilar};
