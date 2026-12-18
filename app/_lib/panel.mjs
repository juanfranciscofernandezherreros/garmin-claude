// Invocar la Lambda privada del panel (spec 0103, D2), común al puente de /api/v1/ y al MCP (spec 0104).
// `evento` tiene la forma que espera app/lambda_handler.py. Devuelve null si el panel no está configurado o la Lambda
// falla; si no, {status, headers, body} con el cuerpo ya descomprimido. No registra nada del evento ni de la respuesta.
// Spec 0106 (T017): todo evento es del contrato privado v2, con la identidad que el servidor ha derivado de la sesión
// (o del token del MCP) y un request_id aleatorio; nunca con datos de identidad que mande el cliente.
import { InvokeCommand, LambdaClient } from '@aws-sdk/client-lambda';
import { randomBytes } from 'node:crypto';
import { gunzipSync } from 'node:zlib';

const FUNCION = /^[A-Za-z0-9_-]{1,64}$/;
const REGION = /^arn:aws:amplifygen3:([a-z]{2}(?:-[a-z]+)+-\d):/;
let lambda;

// Spec 0106 (T043): la cuenta propietaria (y el MCP) usa la función de siempre; una cuenta ordinaria, solo la pública
// (15 s, GARMIN_LAMBDA_PANEL_PUBLICO). Si esa no está configurada, no se invoca nada: nunca la del propietario.
export function configurado(rol = 'propietario') {
  const funcion = rol === 'propietario' ? process.env.GARMIN_LAMBDA_PANEL : process.env.GARMIN_LAMBDA_PANEL_PUBLICO;
  const region = REGION.exec(process.env.AMPLIFY_BACKEND_BRANCH_ARN ?? '')?.[1];
  return funcion && FUNCION.test(funcion) && region ? { funcion, region } : null;
}

// El evento v2: la identidad tiene que ser {user_id entero positivo, rol} y el origen «web» o «mcp».
export function eventoPanel(identidad, origen, peticion) {
  const id = identidad?.user_id;
  if (!Number.isSafeInteger(id) || id <= 0 || !['usuario', 'propietario'].includes(identidad?.rol)) {
    throw new Error('identidad no válida');
  }
  if (!['web', 'mcp'].includes(origen)) throw new Error('origen no válido');
  return { ...peticion, version: 2, identidad: { user_id: id, rol: identidad.rol }, origen,
           request_id: randomBytes(16).toString('hex') };
}

export async function invocarPanel(evento) {
  const config = configurado(evento?.identidad?.rol === 'propietario' ? 'propietario' : 'usuario');
  if (!config) return null;
  lambda ??= new LambdaClient({ region: config.region });
  const r = await lambda.send(new InvokeCommand({ FunctionName: config.funcion,
                                                  Payload: Buffer.from(JSON.stringify(evento)) }));
  if (r.FunctionError || !r.Payload) return null;
  const salida = JSON.parse(Buffer.from(r.Payload).toString('utf-8'));
  let body = Buffer.from(salida.body ?? '', 'base64');
  if (salida.headers?.['content-encoding'] === 'gzip') body = gunzipSync(body);  // la plataforma comprime ella
  return { status: salida.statusCode, headers: salida.headers ?? {}, body };
}
