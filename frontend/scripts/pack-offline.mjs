// Mete el script clásico, los estilos y (si se da) el snapshot dentro de un único HTML sin referencias externas.
//   node scripts/pack-offline.mjs --salida RUTA|- [--snapshot RUTA.json|-] [--dist dist-offline]   («-»: entrada o salida)
// El snapshot es {"dashboard": respuesta de /dashboard, "vistas": respuesta de /vistas}. No registra su contenido.
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export const ID_SNAPSHOT = 'garmin-snapshot';

// Sin conexiones de ninguna clase: el navegador las rechaza aunque alguien las intentara.
// «'self'» solo lo usa la APK, para cargar su cordova.js
const CSP =
  "default-src 'none'; script-src 'unsafe-inline' 'self'; style-src 'unsafe-inline'; font-src data:; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'";

/** Nada dentro del script puede cerrarlo ni abrir un comentario de HTML. */
export const escaparScript = (js) => js.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--');
export const escaparEstilo = (css) => css.replace(/<\/(style)/gi, '<\\/$1');
/** JSON dentro de HTML: todos los «<» como \u003c, que al leerlo vuelven a ser «<». */
export const escaparJson = (datos) =>
  JSON.stringify(datos)
    .replace(/</g, '\\u003c')
    .replace(/\u2028/g, '\\u2028')
    .replace(/\u2029/g, '\\u2029');

export function empaquetar({ html, js, css, snapshot }) {
  const sinEnlaces = html
    .replace(/[ \t]*<script\b[^>]*\bsrc=[^>]*><\/script>\r?\n?/g, '')
    .replace(/[ \t]*<link\b[^>]*\brel="(?:stylesheet|modulepreload)"[^>]*>\r?\n?/g, '');
  const datos = snapshot
    ? `<script type="application/json" id="${ID_SNAPSHOT}">${escaparJson(snapshot)}</script>\n`
    : '';
  // Funciones como segundo argumento: un «$&» dentro del código no se interpreta
  return (
    sinEnlaces
      .replace(
        /<head>/,
        () =>
          `<head>\n<meta http-equiv="Content-Security-Policy" content="${CSP}">\n<style>${escaparEstilo(css)}</style>`,
      )
      // Termina en «</body></html>»: la APK añade ahí su cordova.js
      .replace(/<\/body>\s*<\/html>\s*$/, () => `${datos}<script>${escaparScript(js)}</script>\n</body></html>`)
  );
}

function leerSalida(dist) {
  const recursos = readdirSync(path.join(dist, 'assets'));
  const unico = (ext) => {
    const hay = recursos.filter((n) => n.endsWith(ext));
    if (hay.length !== 1) throw new Error(`se esperaba un único ${ext} en ${dist}/assets y hay ${hay.length}`);
    return readFileSync(path.join(dist, 'assets', hay[0]), 'utf8');
  };
  return { html: readFileSync(path.join(dist, 'index.html'), 'utf8'), js: unico('.js'), css: unico('.css') };
}

function principal(args) {
  const opcion = (n) => {
    const i = args.indexOf(`--${n}`);
    return i < 0 ? undefined : args[i + 1];
  };
  const salida = opcion('salida');
  if (!salida) throw new Error('falta --salida RUTA');
  const dist = opcion('dist') ?? path.join(import.meta.dirname, '..', 'dist-offline');
  const ruta = opcion('snapshot');
  const snapshot = ruta ? JSON.parse(readFileSync(ruta === '-' ? 0 : ruta, 'utf8')) : undefined;
  const html = empaquetar({ ...leerSalida(dist), snapshot });
  if (salida === '-') return void process.stdout.write(html);
  mkdirSync(path.dirname(path.resolve(salida)), { recursive: true });
  writeFileSync(salida, html, 'utf8');
  console.log(`HTML sin conexión: ${(Buffer.byteLength(html) / 1024).toFixed(0)} KiB`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) principal(process.argv.slice(2));
