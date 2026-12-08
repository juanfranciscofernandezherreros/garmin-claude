// Regresión del dashboard conectado (spec 0089, T023). Con datos inventados: ni base, ni Garmin, ni .env.
//
//   node frontend/tests/dashboard-regression.js
//
// Arranca servidor_prueba.py (API en 5182, frontend en 5180 y página con datos dentro en 5181) y un Edge o Chrome sin
// ventana, y le pasa comprobar_navegador.js: diez pestañas en escritorio y 375 px, claro y oscuro, consola, scroll,
// mismos textos que la página de siempre, notas y comidas, y qué se ve cuando la API no responde.
// PYTHON: el intérprete con las dependencias; por defecto, el de .venv.
// GARMIN_PRUEBA_BASE: otro primer puerto (usa base, base+1 y base+2) si el dashboard está abierto.
'use strict';
const {spawn, execFile} = require('node:child_process');
const fs = require('node:fs');
const net = require('node:net');
const os = require('node:os');
const path = require('node:path');
const readline = require('node:readline');

const ROOT = path.resolve(__dirname, '..', '..');
const PYTHON = process.env.PYTHON || path.join(ROOT, '.venv', 'Scripts', 'python.exe');
const BASE = Number(process.env.GARMIN_PRUEBA_BASE || 5180);
const OPCIONES = {conectado: true, hoy: '2026-12-08T10:00:00', referencia: `http://127.0.0.1:${BASE + 1}/`,
                  sinApi: `http://127.0.0.1:${BASE}/sin-api/index.html`};

const libre = (puerto) => new Promise(ok => {
  const s = net.createServer().once('error', () => ok(false)).once('listening', () => s.close(() => ok(true)));
  s.listen(puerto, '127.0.0.1');
});
const espera = (ms) => new Promise(r => setTimeout(r, ms));

async function principal() {
  for (const p of [BASE, BASE + 1, BASE + 2]) {
    if (!await libre(p)) throw new Error(`el puerto ${p} está ocupado: cierra el dashboard y repite`);
  }
  const servidor = spawn(PYTHON, [path.join(__dirname, 'servidor_prueba.py')],
                         {cwd: ROOT, env: {...process.env, PYTHONIOENCODING: 'utf-8'}, stdio: ['pipe', 'pipe', 'inherit']});
  let navegador, perfil;
  try {
    const listo = await new Promise((ok, mal) => {
      readline.createInterface({input: servidor.stdout}).on('line', l => { if (l.startsWith('{"listo"')) ok(JSON.parse(l)); });
      servidor.on('error', mal);
      servidor.on('exit', c => mal(new Error(`el servidor de prueba se ha cerrado (${c})`)));
    });
    if (!listo.navegador) throw new Error('no se encuentra Edge ni Chrome');
    const puerto = await new Promise(ok => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => ok(p)); }); });
    perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'garmin-claude-nav-'));
    navegador = spawn(listo.navegador, ['--headless=new', `--remote-debugging-port=${puerto}`, `--user-data-dir=${perfil}`,
      '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync',
      '--disable-background-networking', '--disable-component-update', '--disable-default-apps',
      '--remote-allow-origins=*', 'about:blank'], {stdio: 'ignore'});
    for (let i = 0; ; i++) {
      try { await (await fetch(`http://127.0.0.1:${puerto}/json/version`)).json(); break; }
      catch (e) { if (i > 100) throw new Error('el navegador no ha arrancado'); await espera(100); }
    }
    const salida = await new Promise(ok => execFile(process.execPath,
      [path.join(ROOT, 'comprobar_navegador.js'), String(puerto), `http://127.0.0.1:${BASE}/`, JSON.stringify(OPCIONES)],
      {encoding: 'utf8', timeout: 180000, maxBuffer: 1 << 24}, (e, stdout, stderr) => ok(stdout || stderr)));
    return JSON.parse(salida);
  } finally {
    if (navegador) navegador.kill();
    servidor.stdin.end();
    await espera(1000);
    servidor.kill();
    if (perfil) try { fs.rmSync(perfil, {recursive: true, force: true, maxRetries: 10, retryDelay: 200}); } catch (e) { /* temporal */ }
  }
}

principal().then(r => {
  console.log(`${r.resumen.pestanas} pestañas en ${r.resumen.vistas.join(', ')}`);
  for (const h of r.resumen.hechos || []) console.log('  ' + h);
  for (const a of r.avisos) console.log('  aviso: ' + a);
  for (const e of r.errores) console.log('  ERROR ' + e);
  console.log(r.errores.length ? `regresion: ${r.errores.length} error(es)` : 'regresion: OK');
  process.exit(r.errores.length ? 1 : 0);
}).catch(e => { console.log('  ERROR ' + e.message); console.log('regresion: 1 error(es)'); process.exit(1); });
