// Las dos llamadas de Entrenamientos (spec 0098): el PDF va tal cual, como cuerpo binario, a la API de este ordenador.
import { crearCliente, datos } from '@/api/client';
import type { components } from '@/api/generated/schema';

export type Sesion = components['schemas']['SesionPdf'];
export type Importacion = components['schemas']['ImportacionPdf'];
export type Publicacion = components['schemas']['PublicacionPdf'];
export type Resultado = components['schemas']['ResultadoPublicacionPdf'];
export type Pendiente = components['schemas']['PendientePublicacion'];
export type Paso = components['schemas']['PasoPdf'];
export type Repeticion = components['schemas']['RepeticionPdf'];
export type PasoSesion = Paso | Repeticion;

export const MAXIMO_PDF_BYTES = 10_000_000;

const cliente = () => crearCliente(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN);

export function interpretarPdf(fichero: File): Promise<Importacion> {
  return datos(
    cliente().POST('/api/v1/entrenamientos-pdf/interpretar', {
      body: fichero as unknown as string,
      bodySerializer: (cuerpo) => cuerpo as unknown as Blob,
      headers: { 'Content-Type': 'application/pdf' },
    }),
  );
}

/** Lo sin resolver, leído de la base de este ordenador: no consulta a Garmin. */
export function listarPendientes(signal?: AbortSignal) {
  return datos(cliente().GET('/api/v1/entrenamientos-pdf/publicaciones', { signal }));
}

/** Vuelve a poner en el calendario una sesión ya creada. No sube nada. */
export function reprogramarSesion(clave: string): Promise<Resultado> {
  return datos(
    cliente().POST('/api/v1/entrenamientos-pdf/publicaciones/{idempotencyKey}/programar', {
      params: { path: { idempotencyKey: clave } },
    }),
  );
}

/** Repetir la llamada con la misma clave solo devuelve lo que ya pasó: no vuelve a subir nada. */
export function publicarSesion(clave: string, cuerpo: Publicacion): Promise<Resultado> {
  return datos(
    cliente().POST('/api/v1/entrenamientos-pdf/publicaciones', {
      params: { header: { 'Idempotency-Key': clave } },
      body: cuerpo,
    }),
  );
}
