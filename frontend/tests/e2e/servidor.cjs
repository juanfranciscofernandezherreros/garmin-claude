// La web React compilada y una API de mentira con los fixtures de la spec 0093. DATOS INVENTADOS: sin base, sin Garmin
// y sin .env. Un solo puerto en 127.0.0.1; en /base-caida/ la misma página apuntando a una API sin base.
// Las escrituras de notas y comidas se guardan solo en memoria.
'use strict';
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');

const PUERTO = Number(process.env.GARMIN_E2E_PUERTO || 5290);
const FRONTEND = path.resolve(__dirname, '..', '..');
const DIST = path.join(FRONTEND, 'dist-react');
const FIXTURES = path.join(FRONTEND, 'tests', 'fixtures');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };

const leer = (ruta) => JSON.parse(fs.readFileSync(path.join(FIXTURES, ruta), 'utf8'));
const casos = Object.fromEntries(
  ['health', 'dashboard', 'estado', 'vistas', 'notas', 'comidas', 'comparacion'].map((n) => [
    n,
    leer(`completo/${n}.json`),
  ]),
);
const fichas = leer('completo/fichas.json').cuerpo.fichas;
const SIN_BASE = leer('errores.json').casos.base_no_disponible;

// Spec 0100: PLAN consulta la sincronización al abrirse. Sin nada descargado, comparado ni aplicado.
const PLAN_GARMIN = {
  estado: { descarga: null, comparacion: null, pendientes: 0, conflictos: 0, inciertas: 0 },
  diferencias: { desde: null, hasta: null, comparadaEn: null, actualizada: true, diferencias: [] },
  operaciones: { operaciones: [] },
};

// Spec 0106: en /nueva/ la misma página como una cuenta recién creada (sin actividades ni plan) con un borrador en
// memoria. Su ETag es otro: el de la cuenta de los fixtures no le sirve.
const NUEVA = {
  estado: {
    ...casos.estado.cuerpo,
    actividades: 0,
    estado_datos: 'sin_datos',
    estado_plan: 'ausente',
    capabilities: { notas: true, comidas: true, sincronizar: false, publicar_garmin: false, interpretar_pdf: false },
  },
  vistas: {
    ...casos.vistas.cuerpo,
    views: null,
    estado_datos: 'sin_datos',
    estado_plan: 'ausente',
    // Spec 0106 (P6): lo que no depende del plan, vacío en una cuenta nueva
    parciales: {
      hechas: {},
      actividad: { tipos: casos.vistas.cuerpo.views.actividad.tipos, periodos: [], lista: [] },
      peso: {
        vacio: true,
        aviso: 'Aún no hay mediciones de la báscula.',
        proxima: casos.vistas.cuerpo.views.peso.proxima,
      },
    },
  },
};
// Cada caso de Playwright tiene su propio borrador; dos tamaños de pantalla pueden ejecutarse en paralelo.
const borradoresNuevos = new Map();

// Spec 0106 (T054): la cuenta de /nueva/. Exportar y eliminar piden reautenticación la primera vez.
let cuentaNueva = {
  nombre_visible: null,
  preferencias: {},
  estado: 'activo',
  capacidades: NUEVA.estado.capabilities,
  privacidad: {},
  ambito_sesion: 'prueba',
};
let reciente = false;
const PAGINAS = [
  {
    tabla: 'perfil_cuenta',
    filas: [{ nombre_visible: null }],
    cursor: 'cursor-inventado-1',
    total_tablas: 2,
    tabla_numero: 1,
  },
  {
    tabla: 'notas',
    filas: [{ id: 1, fecha: '2026-12-01', texto: 'Nota inventada' }],
    cursor: null,
    total_tablas: 2,
    tabla_numero: 2,
  },
];

function cuerpoDe(req, alTerminar) {
  let texto = '';
  req.on('data', (d) => (texto += d));
  req.on('end', () => alTerminar(texto ? JSON.parse(texto) : {}));
}

function apiNueva(req, res, ruta) {
  const [rutaSola, consulta] = ruta.split('?');
  const idBorrador = req.headers['x-e2e-borrador'] ?? 'default';
  const borradorNueva = borradoresNuevos.get(idBorrador);
  if (rutaSola === 'cuenta' && req.method === 'GET') return responder(res, 200, cuentaNueva);
  if (rutaSola === 'cuenta' && req.method === 'PATCH')
    return cuerpoDe(req, (d) => {
      cuentaNueva = { ...cuentaNueva, nombre_visible: d.quitar_nombre ? null : d.nombre_visible };
      responder(res, 200, cuentaNueva);
    });
  if (rutaSola === 'cuenta/privacidad')
    return cuerpoDe(req, (d) => {
      cuentaNueva = {
        ...cuentaNueva,
        privacidad: {
          ...cuentaNueva.privacidad,
          [d.finalidad]: { aceptada: d.aceptada, version_aviso: d.version_aviso, fecha: '2026-12-17T10:00:00+00:00' },
        },
      };
      responder(res, 200, cuentaNueva);
    });
  if (rutaSola === 'auth/reautenticar')
    return cuerpoDe(req, (d) => {
      reciente = d.password === 'clave larga inventada';
      res.writeHead(reciente ? 204 : 401);
      res.end();
    });
  if (rutaSola.startsWith('cuenta/exportacion') || rutaSola === 'cuenta/eliminacion') {
    if (!reciente)
      return responder(res, 401, { code: 'reautenticar', message: 'Vuelve a escribir tu contraseña para continuar.' });
    if (rutaSola === 'cuenta/eliminacion')
      return responder(res, 202, { estado: 'borrando', fase: 'proveedor_pendiente' });
    if (consulta) reciente = false; // cada prueba vuelve a pedir la contraseña
    return responder(res, 200, consulta ? PAGINAS[1] : PAGINAS[0]);
  }

  if (req.method === 'GET' && NUEVA[ruta]) return responder(res, 200, NUEVA[ruta], { ETag: '"nueva"' });
  if (req.method === 'GET' && ['notas', 'comidas', 'seguimiento'].includes(ruta))
    return responder(res, 200, { items: [] });
  if (ruta === 'plan/borrador' && req.method === 'GET')
    return borradorNueva
      ? responder(res, 200, borradorNueva)
      : responder(res, 404, { code: 'no_existe', message: 'No existe.' });
  const m = /^plan\/borrador\/([a-z]+)\/(.+)$/.exec(ruta);
  if (m && req.method === 'PUT') {
    let texto = '';
    req.on('data', (d) => (texto += d));
    return req.on('end', () => {
      const { expected_version, datos } = JSON.parse(texto);
      const actual = borradoresNuevos.get(idBorrador);
      if (expected_version !== (actual?.version ?? 0))
        return responder(res, 409, { code: 'conflicto', message: 'Ha cambiado.' });
      const contenido = { ...(actual?.contenido ?? {}) };
      contenido[m[1]] = { ...(contenido[m[1]] ?? {}), [m[2]]: datos };
      const actualizado = { version: expected_version + 1, contenido };
      borradoresNuevos.set(idBorrador, actualizado);
      return responder(res, 200, actualizado);
    });
  }
  if (ruta === 'plan/borrador/publicar')
    return responder(res, 400, { code: 'regla', message: 'El borrador no está completo: no se ha publicado nada.' });
  return responder(res, 404, { code: 'no_existe', message: 'No existe.' });
}

function responder(res, estado, cuerpo, cabeceras = {}) {
  const datos = cuerpo === undefined ? '' : JSON.stringify(cuerpo);
  res.writeHead(estado, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...cabeceras });
  res.end(datos);
}

function api(req, res, ruta) {
  const [recurso, id, numero] = ruta.split('/');
  if (recurso === 'vistas' && id === 'actividad' && req.method === 'GET') {
    const ficha = fichas[numero];
    return ficha ? responder(res, 200, ficha) : responder(res, 404, { code: 'no_existe', message: 'No existe.' });
  }
  if (recurso === 'plan-garmin' && req.method === 'GET' && PLAN_GARMIN[id]) return responder(res, 200, PLAN_GARMIN[id]);
  const caso = casos[recurso];
  if (!caso) return responder(res, 404, { code: 'peticion', message: 'No existe.' });
  if (req.method === 'GET') {
    const marca = '"fixtures"';
    if ((recurso === 'dashboard' || recurso === 'estado') && req.headers['if-none-match'] === marca)
      return responder(res, 304, undefined, { ETag: marca });
    return responder(
      res,
      caso.estado,
      caso.cuerpo,
      recurso === 'dashboard' || recurso === 'estado' ? { ETag: marca } : {},
    );
  }
  if (recurso !== 'notas' && recurso !== 'comidas')
    return responder(res, 405, { code: 'peticion', message: 'No se puede.' });
  let texto = '';
  req.on('data', (d) => {
    texto += d;
  });
  req.on('end', () => {
    const lista = caso.cuerpo.items;
    const datos = texto ? JSON.parse(texto) : {};
    if (req.method === 'POST') {
      const nuevo = { id: Math.max(0, ...lista.map((x) => x.id)) + 1, ...datos };
      lista.push(nuevo);
      return responder(res, 201, nuevo);
    }
    const i = lista.findIndex((x) => x.id === Number(id));
    if (i < 0) return responder(res, 404, { code: 'no_existe', message: 'No existe.' });
    if (req.method === 'PATCH') return responder(res, 200, Object.assign(lista[i], datos));
    return responder(res, 200, lista.splice(i, 1)[0]);
  });
}

http
  .createServer((req, res) => {
    let ruta = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
    const caida = ruta.startsWith('/base-caida/');
    const nueva = ruta.startsWith('/nueva/');
    // Spec 0106: una cuenta sin Garmin conectado (el BFF responde sin_conexion_garmin a todo)
    const sinGarmin = ruta.startsWith('/sin-garmin/');
    if (sinGarmin) ruta = ruta.slice('/sin-garmin'.length);
    if (caida) ruta = ruta.slice('/base-caida'.length);
    if (nueva) ruta = ruta.slice('/nueva'.length);
    if (ruta.startsWith('/api/v1/')) {
      if (caida) return responder(res, SIN_BASE.estado, SIN_BASE.cuerpo);
      if (sinGarmin)
        return responder(res, 503, {
          code: 'sin_conexion_garmin',
          message: 'Tu cuenta todavía no está conectada a Garmin.',
          request_id: null,
          field_errors: null,
        });
      // La reautenticación va al origen de la página (como el BFF), no a la API de /nueva/
      if (ruta === '/api/v1/auth/reautenticar') return apiNueva(req, res, 'auth/reautenticar');
      if (nueva)
        return apiNueva(
          req,
          res,
          ruta.slice('/api/v1/'.length) +
            (new URL(req.url, 'http://x').search ? '?' + new URL(req.url, 'http://x').search.slice(1) : ''),
        );
      return api(req, res, ruta.slice('/api/v1/'.length));
    }
    const fichero = path.join(DIST, ruta === '/' ? 'index.html' : ruta);
    if (!fichero.startsWith(DIST) || !fs.existsSync(fichero) || !fs.statSync(fichero).isFile()) {
      res.writeHead(404);
      return res.end();
    }
    let datos = fs.readFileSync(fichero);
    if (fichero.endsWith('index.html')) {
      const origen = `http://127.0.0.1:${PUERTO}${caida ? '/base-caida' : nueva ? '/nueva' : sinGarmin ? '/sin-garmin' : ''}`;
      datos = String(datos).replace('<head>', `<head><script>window.GARMIN_API_ORIGIN='${origen}'</script>`);
    }
    res.writeHead(200, {
      'Content-Type': `${TIPOS[path.extname(fichero)] || 'application/octet-stream'}; charset=utf-8`,
    });
    res.end(datos);
  })
  .listen(PUERTO, '127.0.0.1');
