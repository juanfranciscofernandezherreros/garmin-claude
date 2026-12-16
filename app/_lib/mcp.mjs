// Conector MCP de producción (spec 0104): protocolo y herramientas, sin dependencias ni estado.
// Solo lectura (decisión M1): cada herramienta es una petición GET de /api/v1/ que `leer` pasa a la Lambda privada.
// `leer(ruta, query)` devuelve {status, body} o null si el servicio privado no responde. Nada se registra.

export const VERSIONES = ['2025-06-18', '2025-03-26', '2024-11-05'];
export const LIMITE_TEXTO = 500_000;
const SERVIDOR = { name: 'garmin-nube', title: 'Panel de entrenamiento (Amplify)', version: '1.0.0' };
const INSTRUCCIONES = 'Datos del panel de entrenamiento del propietario, de la base de Amplify y solo de lectura. '
  + 'Empieza por `estado` o por `vistas` sin pestaña para ver qué hay; `vistas` con una pestaña da lo que enseña la web.';
const SIN_SERVICIO = 'No se pudo conectar con el servicio privado.';

const ID = { type: 'integer', minimum: 0, maximum: 999_999_999_999_999 };
const NADA = { type: 'object', properties: {}, additionalProperties: false };
const simple = (name, ruta, description) => ({ name, description, inputSchema: NADA, ruta: () => [ruta, ''] });

export const HERRAMIENTAS = [
  simple('estado', '/api/v1/estado', 'Estado del panel: última sincronización con Garmin y cuántas actividades hay.'),
  {
    name: 'vistas',
    description: 'Lo que enseña cada pestaña de la web (hoy, resumen, agenda, forma, actividad, plan, artículos, '
      + 'nutrición, peso…). Sin `pestana`, solo la lista de pestañas y la fecha de hoy.',
    inputSchema: { type: 'object', properties: { pestana: { type: 'string', pattern: '^[A-Za-z0-9_-]{1,40}$',
      description: 'Clave de la pestaña, tal como sale en la lista.' } }, additionalProperties: false },
    ruta: () => ['/api/v1/vistas', ''],
    despues: (datos, { pestana }) => {
      const views = datos?.views ?? {};
      if (pestana === undefined) {
        return { today: datos?.today, generated_at: datos?.generated_at, pestanas: Object.keys(views) };
      }
      if (!Object.hasOwn(views, pestana)) throw new ErrorHerramienta(`No hay pestaña «${pestana}». Pestañas: ${Object.keys(views).join(', ')}.`);
      return views[pestana];
    },
  },
  {
    name: 'actividad',
    description: 'Ficha de una actividad (parciales, pulso, ritmo…) por su id, el de la pestaña actividad.',
    inputSchema: { type: 'object', properties: { id: ID }, required: ['id'], additionalProperties: false },
    ruta: ({ id }) => [`/api/v1/vistas/actividad/${id}`, ''],
  },
  {
    name: 'comparar',
    description: 'Compara dos actividades distintas por su id.',
    inputSchema: { type: 'object', properties: { a: ID, b: ID }, required: ['a', 'b'], additionalProperties: false },
    ruta: ({ a, b }) => ['/api/v1/comparacion', `a=${a}&b=${b}`],
  },
  simple('plan', '/api/v1/plan', 'El plan de entrenamiento guardado en la base: semanas, días, carreras y textos.'),
  simple('peso', '/api/v1/peso', 'Pesajes guardados.'),
  simple('bascula', '/api/v1/bascula', 'Mediciones de la báscula (peso, grasa, músculo…).'),
  simple('notas', '/api/v1/notas', 'Notas del propietario.'),
  simple('comidas', '/api/v1/comidas', 'Comidas apuntadas.'),
  simple('seguimiento', '/api/v1/seguimiento', 'Seguimiento diario.'),
  simple('recalculo', '/api/v1/recalculo', 'Recálculo del plan según lo hecho.'),
];
const POR_NOMBRE = new Map(HERRAMIENTAS.map((h) => [h.name, h]));

class ErrorHerramienta extends Error {}
class ErrorParametros extends Error {}

// Comprueba los argumentos contra el esquema (solo lo que usan estas herramientas).
function validar(esquema, args) {
  if (args === undefined || args === null) args = {};
  if (typeof args !== 'object' || Array.isArray(args)) throw new ErrorParametros('Los argumentos deben ser un objeto.');
  for (const clave of Object.keys(args)) {
    if (!Object.hasOwn(esquema.properties, clave)) throw new ErrorParametros(`Argumento desconocido: ${clave}.`);
  }
  for (const clave of esquema.required ?? []) {
    if (args[clave] === undefined) throw new ErrorParametros(`Falta el argumento ${clave}.`);
  }
  const limpio = {};
  for (const [clave, regla] of Object.entries(esquema.properties)) {
    let valor = args[clave];
    if (valor === undefined) continue;
    if (regla.type === 'integer') {
      if (typeof valor === 'string' && /^\d{1,15}$/.test(valor)) valor = Number(valor);
      if (!Number.isSafeInteger(valor) || valor < regla.minimum || valor > regla.maximum) {
        throw new ErrorParametros(`${clave} debe ser un número entero válido.`);
      }
    } else if (typeof valor !== 'string' || !new RegExp(regla.pattern).test(valor)) {
      throw new ErrorParametros(`${clave} no es válido.`);
    }
    limpio[clave] = valor;
  }
  return limpio;
}

const texto = (t, isError = false) => ({ content: [{ type: 'text', text: t }], isError });

async function llamar(herramienta, args, leer) {
  const [ruta, query] = herramienta.ruta(args);
  let r;
  try {
    r = await leer(ruta, query);
  } catch {
    r = null;
  }
  if (!r) return texto(SIN_SERVICIO, true);
  let datos;
  try {
    datos = JSON.parse(Buffer.from(r.body ?? '').toString('utf-8'));
  } catch {
    datos = null;
  }
  if (r.status >= 400 || datos === null) {
    const mensaje = typeof datos?.message === 'string' ? datos.message : SIN_SERVICIO;
    return texto(mensaje, true);
  }
  try {
    if (herramienta.despues) datos = herramienta.despues(datos, args);
  } catch (e) {
    if (e instanceof ErrorHerramienta) return texto(e.message, true);
    throw e;
  }
  const salida = JSON.stringify(datos);
  if (salida.length > LIMITE_TEXTO) {
    return texto('La respuesta es demasiado grande; filtra más (por ejemplo, `vistas` con una pestaña).', true);
  }
  return texto(salida);
}

const error = (id, code, message) => ({ jsonrpc: '2.0', id: id ?? null, error: { code, message } });

// Atiende un mensaje JSON-RPC ya leído. Devuelve {status: 202} para notificaciones y respuestas del cliente, o
// {status: 200, cuerpo} con la respuesta.
export async function atender(mensaje, leer) {
  if (Array.isArray(mensaje)) return { status: 200, cuerpo: error(null, -32600, 'No se admiten lotes.') };
  if (!mensaje || typeof mensaje !== 'object' || mensaje.jsonrpc !== '2.0') {
    return { status: 200, cuerpo: error(mensaje?.id, -32600, 'Petición JSON-RPC no válida.') };
  }
  const { id, method, params } = mensaje;
  if (typeof method !== 'string') {
    if (id !== undefined && ('result' in mensaje || 'error' in mensaje)) return { status: 202 };
    return { status: 200, cuerpo: error(id, -32600, 'Petición JSON-RPC no válida.') };
  }
  if (id === undefined) return { status: 202 };  // notificación (notifications/initialized, cancelled…)
  if (typeof id !== 'string' && typeof id !== 'number') {
    return { status: 200, cuerpo: error(null, -32600, 'Identificador no válido.') };
  }
  const ok = (result) => ({ status: 200, cuerpo: { jsonrpc: '2.0', id, result } });
  switch (method) {
    case 'initialize': {
      const pedida = params?.protocolVersion;
      return ok({ protocolVersion: VERSIONES.includes(pedida) ? pedida : VERSIONES[0],
                  capabilities: { tools: { listChanged: false } }, serverInfo: SERVIDOR,
                  instructions: INSTRUCCIONES });
    }
    case 'ping':
      return ok({});
    case 'tools/list':
      return ok({ tools: HERRAMIENTAS.map(({ name, description, inputSchema }) => (
        { name, description, inputSchema, annotations: { readOnlyHint: true, openWorldHint: false } })) });
    case 'tools/call': {
      const herramienta = typeof params?.name === 'string' ? POR_NOMBRE.get(params.name) : undefined;
      if (!herramienta) return { status: 200, cuerpo: error(id, -32602, 'Herramienta desconocida.') };
      let args;
      try {
        args = validar(herramienta.inputSchema, params.arguments);
      } catch (e) {
        if (e instanceof ErrorParametros) return { status: 200, cuerpo: error(id, -32602, e.message) };
        throw e;
      }
      return ok(await llamar(herramienta, args, leer));
    }
    default:
      return { status: 200, cuerpo: error(id, -32601, 'Método no disponible.') };
  }
}
