// Invocar la Lambda privada del panel (spec 0103, D2), común al puente de /api/v1/ y al MCP (spec 0104).
// `evento` tiene la forma que espera app/lambda_handler.py. Devuelve null si el panel no está configurado o la Lambda
// falla; si no, {status, headers, body} con el cuerpo ya descomprimido. No registra nada del evento ni de la respuesta.
import { InvokeCommand, LambdaClient } from '@aws-sdk/client-lambda';
import { gunzipSync } from 'node:zlib';

const FUNCION = /^[A-Za-z0-9_-]{1,64}$/;
const REGION = /^arn:aws:amplifygen3:([a-z]{2}(?:-[a-z]+)+-\d):/;
let lambda;

export function configurado() {
  const funcion = process.env.GARMIN_LAMBDA_PANEL;
  const region = REGION.exec(process.env.AMPLIFY_BACKEND_BRANCH_ARN ?? '')?.[1];
  return funcion && FUNCION.test(funcion) && region ? { funcion, region } : null;
}

export async function invocarPanel(evento) {
  const config = configurado();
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
