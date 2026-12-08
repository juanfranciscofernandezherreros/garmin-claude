// Servidor de fixtures y Edge o Chrome sin ventana, por CDP y sin dependencias (spec 0093, T004 y T005).
// PYTHON: el intérprete; por defecto, el de .venv. GARMIN_PRUEBA_BASE: primer puerto (usa base, base+1 y base+2).
'use strict';
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const net = require('node:net');
const os = require('node:os');
const path = require('node:path');
const readline = require('node:readline');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const PYTHON = process.env.PYTHON || path.join(ROOT, '.venv', 'Scripts', 'python.exe');
const BASE = Number(process.env.GARMIN_PRUEBA_BASE || 5280);
const HOY = '2026-12-08T10:30:00';  // el «hoy» de los fixtures
const REACT = process.argv.includes('--react');  // mide o captura la web nueva
// Cuándo está la página con sus datos pintados, en cada interfaz
const LISTA = REACT
  ? `!!document.querySelector('main h2') && !document.querySelector('main [role="status"] .sr-only')`
  : 'document.body.dataset.lista === "1"';

const espera = (ms) => new Promise(r => setTimeout(r, ms));
const libre = (puerto) => new Promise(ok => {
  const s = net.createServer().once('error', () => ok(false)).once('listening', () => s.close(() => ok(true)));
  s.listen(puerto, '127.0.0.1');
});
const puertoSuelto = () => new Promise(ok => {
  const s = net.createServer();
  s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => ok(p)); });
});

// Arranca todo, llama a trabajo(pagina) y lo cierra siempre
async function conNavegador(trabajo) {
  for (const p of [BASE, BASE + 1, BASE + 2]) {
    if (!await libre(p)) throw new Error(`el puerto ${p} está ocupado: usa GARMIN_PRUEBA_BASE`);
  }
  const servidor = spawn(PYTHON, [path.join(__dirname, 'servidor_fixtures.py'), String(BASE), ...(REACT ? ['react'] : [])],
    {cwd: ROOT, env: {...process.env, PYTHONIOENCODING: 'utf-8'}, stdio: ['pipe', 'pipe', 'inherit']});
  let navegador, perfil, ws;
  try {
    const listo = await new Promise((ok, mal) => {
      readline.createInterface({input: servidor.stdout}).on('line', l => { if (l.startsWith('{"listo"')) ok(JSON.parse(l)); });
      servidor.on('error', mal);
      servidor.on('exit', c => mal(new Error(`el servidor de fixtures se ha cerrado (${c})`)));
    });
    if (!listo.navegador) throw new Error('no se encuentra Edge ni Chrome');
    const puerto = await puertoSuelto();
    perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'garmin-claude-nav-'));
    navegador = spawn(listo.navegador, ['--headless=new', `--remote-debugging-port=${puerto}`, `--user-data-dir=${perfil}`,
      '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync', '--hide-scrollbars',
      '--disable-background-networking', '--disable-component-update', '--disable-default-apps',
      '--remote-allow-origins=*', 'about:blank'], {stdio: 'ignore'});
    let lista;
    for (let i = 0; ; i++) {
      try {
        lista = await (await fetch(`http://127.0.0.1:${puerto}/json/list`)).json();
        if (lista.some(t => t.type === 'page')) break;
      } catch (e) { /* aún no ha arrancado */ }
      if (i > 100) throw new Error('el navegador no ha arrancado');
      await espera(100);
    }
    const version = (await (await fetch(`http://127.0.0.1:${puerto}/json/version`)).json()).Browser;
    ws = new WebSocket(lista.find(t => t.type === 'page').webSocketDebuggerUrl);
    await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = () => mal(new Error('no se pudo abrir el WebSocket')); });

    let n = 0;
    const pendientes = new Map(), oyentes = new Set();
    ws.onmessage = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id && pendientes.has(m.id)) {
        const {ok, mal} = pendientes.get(m.id);
        pendientes.delete(m.id);
        m.error ? mal(new Error(m.error.message)) : ok(m.result);
      } else if (m.method) oyentes.forEach(f => f(m));
    };
    const cdp = (method, params = {}) => new Promise((ok, mal) => {
      const id = ++n;
      pendientes.set(id, {ok, mal});
      ws.send(JSON.stringify({id, method, params}));
    });
    const errores = [];
    oyentes.add(m => {
      if (m.method === 'Runtime.exceptionThrown') errores.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).split('\n')[0]);
      else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errores.push(m.params.args.map(a => a.value ?? a.description).join(' ').slice(0, 160));
      else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errores.push(m.params.entry.text.slice(0, 160));
    });
    for (const d of ['Runtime', 'Page', 'Log', 'Network', 'Performance']) await cdp(`${d}.enable`);
    await cdp('Emulation.setTimezoneOverride', {timezoneId: 'Europe/Madrid'});
    await cdp('Emulation.setLocaleOverride', {locale: 'es-ES'});
    await cdp('Page.addScriptToEvaluateOnNewDocument', {source: `(()=>{const R=Date,base=new R('${HOY}').getTime(),t=R.now(),ya=()=>base+R.now()-t;
      Date=class extends R{constructor(...a){if(a.length)super(...a);else super(ya())}static now(){return ya()}}})()`});

    const evaluar = async (expresion) => {
      const r = await cdp('Runtime.evaluate', {expression: expresion, awaitPromise: true, returnByValue: true});
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text);
      return r.result.value;
    };
    const hasta = async (expresion, ms = 10000) => {
      for (let i = 0; i < ms / 20; i++) {
        if (await evaluar(expresion)) return;
        await espera(20);
      }
      throw new Error(`no ocurre a tiempo: ${expresion}`);
    };
    const abrir = async (ruta, lista = LISTA) => {
      let quitar;
      const cargada = new Promise(ok => { quitar = m => { if (m.method === 'Page.loadEventFired') ok(); }; oyentes.add(quitar); });
      await cdp('Page.navigate', {url: `http://127.0.0.1:${BASE}/${ruta}`});
      await cargada;
      oyentes.delete(quitar);
      await hasta(lista);
    };
    return await trabajo({cdp, evaluar, hasta, abrir, errores, oyentes, version, dist: listo.dist});
  } finally {
    if (ws) ws.close();
    if (navegador) navegador.kill();
    servidor.stdin.end();
    await espera(800);
    servidor.kill();
    if (perfil) try { fs.rmSync(perfil, {recursive: true, force: true, maxRetries: 10, retryDelay: 200}); } catch (e) { /* temporal */ }
  }
}

module.exports = {conNavegador, espera, ROOT, PYTHON, BASE, REACT, LISTA};
