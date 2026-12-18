// Conector MCP de producción (spec 0104): https://garmin-claude.amplify.app/mcp, Streamable HTTP sin estado y con
// respuestas JSON, para Claude Code y Codex. Solo lectura (M1) y con el token personal del propietario (M2): el
// secreto GARMIN_MCP_TOKEN de Amplify. El token no se registra ni sale en ninguna respuesta. A la Lambda le llegan
// solo peticiones GET de /api/v1/, sin credenciales de Garmin ni la clave de OpenAI.
// Spec 0106 (T039): la identidad es explícita y es la de la única cuenta propietaria activa (garmin.propietario_mcp);
// el conector no elige usuario ni se abre a otras cuentas, y la Lambda vuelve a comprobar la lista de lectura.
import { createHash, timingSafeEqual } from 'node:crypto';
import { autorizar } from '../_lib/autorizacion.mjs';
import { transaccion } from '../_lib/base.mjs';
import { reservarInvocacion } from '../_lib/cuotas.mjs';
import { propietarioMcp } from '../_lib/identidades.mjs';
import { atender } from '../_lib/mcp.mjs';
import { eventoPanel, invocarPanel } from '../_lib/panel.mjs';

export const dynamic = 'force-dynamic';
const LIMITE_CUERPO = 65_536;
const MINIMO_TOKEN = 32;
const CABECERAS = { 'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff' };

const resumen = (texto) => createHash('sha256').update(texto, 'utf8').digest();
const responder = (cuerpo, status = 200, extra = {}) => new Response(cuerpo === null ? null : JSON.stringify(cuerpo), {
  status, headers: { ...CABECERAS, ...(cuerpo === null ? {} : { 'Content-Type': 'application/json' }), ...extra },
});
const fallo = (status, message, extra) => responder({ jsonrpc: '2.0', id: null, error: { code: -32000, message } },
                                                     status, extra);

// Comprueba el acceso antes de leer nada. null si se deja pasar; si no, la respuesta.
function sinAcceso(request) {
  const secreto = process.env.GARMIN_MCP_TOKEN;
  if (!secreto || secreto.length < MINIMO_TOKEN) return fallo(503, 'El conector no está configurado.');
  // Los clientes MCP no son navegadores: una petición con Origin se rechaza (spec 0104, casos límite).
  if (request.headers.get('origin') !== null) return fallo(403, 'Prohibido.');
  const [tipo, token] = (request.headers.get('authorization') ?? '').split(' ');
  if (tipo !== 'Bearer' || !token || !timingSafeEqual(resumen(token), resumen(secreto))) {
    return fallo(401, 'No autorizado.', { 'WWW-Authenticate': 'Bearer' });
  }
  return null;
}

async function leerCuerpo(request) {
  const lector = request.body?.getReader();
  if (!lector) return null;
  const partes = [];
  let total = 0;
  for (;;) {
    const { value, done } = await lector.read();
    if (done) break;
    total += value.length;
    if (total > LIMITE_CUERPO) { await lector.cancel(); return null; }
    partes.push(value);
  }
  return Buffer.concat(partes);
}

async function leer(ruta, query) {
  if (!autorizar('GET', ruta, 'propietario', 'mcp')) return null;
  const propietario = await propietarioMcp(transaccion);
  if (!propietario) return null;
  const reserva = await reservarInvocacion(transaccion, propietario);  // la misma admisión común (T044)
  if (!reserva.ok) return null;
  try {
    return await invocarPanel(eventoPanel(propietario, 'mcp', { method: 'GET', path: ruta, query,
                                                                headers: { 'x-notas': '1' }, body: null }));
  } finally {
    await reserva.liberar();
  }
}

export async function POST(request) {
  const denegado = sinAcceso(request);
  if (denegado) return denegado;
  const crudo = await leerCuerpo(request);
  if (!crudo?.length) return fallo(413, 'Petición vacía o demasiado grande.');
  let mensaje;
  try {
    mensaje = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(crudo));
  } catch {
    return responder({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'JSON no válido.' } }, 400);
  }
  try {
    const r = await atender(mensaje, leer);
    return r.status === 202 ? responder(null, 202) : responder(r.cuerpo);
  } catch {
    return responder({ jsonrpc: '2.0', id: mensaje?.id ?? null, error: { code: -32603, message: 'Error interno.' } });
  }
}

// Sin flujo SSE ni sesiones: GET y DELETE no se admiten (tras comprobar el acceso, para no dar pistas).
function noAdmitido(request) {
  return sinAcceso(request) ?? responder(null, 405, { Allow: 'POST' });
}
export { noAdmitido as GET, noAdmitido as DELETE };
