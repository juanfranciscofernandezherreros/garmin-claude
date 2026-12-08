// Las salidas sin conexión (spec 0089, T039). Con datos inventados: ni base, ni Garmin, ni .env.
//
//   node frontend/tests/offline-regression.js
//
// Genera la página de la APK, datos.json y los JSON del reloj y comprueba: sin recursos externos, sin cliente de la
// API ni cadenas de conexión, versiones, reloj sin nulos y, en un navegador sin ventana y abriendo el fichero
// suelto, las diez pestañas con comprobar.py navegador. PYTHON: el intérprete; por defecto, el de .venv.
'use strict';
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const PYTHON = process.env.PYTHON || path.join(ROOT, '.venv', 'Scripts', 'python.exe');
const python = (args) => execFileSync(PYTHON, args,
  {cwd: ROOT, encoding: 'utf8', env: {...process.env, PYTHONIOENCODING: 'utf-8'}, timeout: 180000});

const errores = [];
const comprobar = (ok, texto) => { if (!ok) errores.push(texto); };
const hayNulos = (o) => o === null || (typeof o === 'object' && Object.values(o).some(hayNulos));
const carpeta = fs.mkdtempSync(path.join(os.tmpdir(), 'garmin-claude-offline-'));
try {
  python([path.join(__dirname, 'pagina_offline.py'), carpeta]);
  const leer = (f) => fs.readFileSync(path.join(carpeta, f), 'utf8');
  const html = leer('index.html'), datos = leer('datos.json');
  comprobar(!/<(?:script|link|img|iframe)[^>]+(?:src|href)=["'](?:https?:)?\/\//i.test(html), 'la página pide un recurso externo');
  comprobar(!html.includes('/api/v1/'), 'la página lleva el cliente de la API');
  comprobar(!/postgres(?:ql)?:\/\/|garmin_tokens|password/i.test(html + datos), 'hay una cadena de conexión o un secreto');
  const version = Number(/const val VERSION_DATOS = (\d+)/.exec(fs.readFileSync(
    path.join(ROOT, 'android/app/src/main/java/com/misentrenamientos/nativa/datos/Datos.kt'), 'utf8'))[1]);
  comprobar(JSON.parse(datos).version === version, 'datos.json no es de la versión que espera la app nativa');
  const reloj = fs.readdirSync(path.join(carpeta, 'reloj'));
  comprobar(reloj.length === 7, 'faltan ficheros del reloj');
  for (const f of reloj) comprobar(!hayNulos(JSON.parse(leer(path.join('reloj', f)))), `${f} del reloj lleva nulos`);
  try {
    const salida = python([path.join(ROOT, 'comprobar.py'), 'navegador', path.join(carpeta, 'index.html')]);
    console.log(salida.trimEnd());
    comprobar(/navegador: OK/.test(salida) && !/se omite/.test(salida), 'la comprobación en el navegador no se ha hecho');
  } catch (e) {
    console.log(String(e.stdout || e.message).trimEnd());
    errores.push('la página sin conexión no pasa la comprobación en el navegador');
  }
} finally {
  fs.rmSync(carpeta, {recursive: true, force: true});
}
errores.forEach(e => console.log('  ERROR ' + e));
console.log(errores.length ? `offline: ${errores.length} error(es)` : 'offline: OK');
process.exit(errores.length ? 1 : 0);
