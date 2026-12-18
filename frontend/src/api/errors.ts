// Un solo tipo de error para la interfaz: «message» ya está en español. No se registran cuerpos ni textos.
export type ClaseError =
  'sin_programa' | 'sin_base' | 'sin_datos' | 'sin_garmin' | 'validacion' | 'conflicto' | 'no_existe' | 'servidor';

// Spec 0108: en la nube (https) no hay programa en el PC que abrir; en el PC, el lanzador es abrir_dashboard.py.
export const enLaNube = (): boolean => typeof window !== 'undefined' && window.location.protocol === 'https:';
export const SIN_PROGRAMA_NUBE = 'El servidor no responde. Vuelve a intentarlo en unos minutos.';
export const SIN_PROGRAMA_PC = 'No responde el programa del dashboard. Vuelve a abrirlo con «abrir_dashboard.py».';
export const sinPrograma = (): string => (enLaNube() ? SIN_PROGRAMA_NUBE : SIN_PROGRAMA_PC);
export const tituloSinPrograma = (): string =>
  enLaNube() ? 'El servidor no responde' : 'No responde el programa del dashboard';
const NO_COMPLETADA = 'No se ha podido completar.';

export class ApiError extends Error {
  readonly clase: ClaseError;
  readonly estado: number;
  readonly codigo: string;
  readonly campos: Record<string, unknown> | null;

  constructor(
    clase: ClaseError,
    mensaje: string,
    extra: { estado?: number; codigo?: string; campos?: Record<string, unknown> | null } = {},
  ) {
    super(mensaje);
    this.name = 'ApiError';
    this.clase = clase;
    this.estado = extra.estado ?? 0;
    this.codigo = extra.codigo ?? clase;
    this.campos = extra.campos ?? null;
  }
}

function clasificar(estado: number, codigo: string): ClaseError {
  if (codigo === 'sin_base') return 'sin_base';
  if (codigo === 'sin_datos') return 'sin_datos';
  if (codigo === 'sin_conexion_garmin') return 'sin_garmin'; // spec 0106: cuenta sin Garmin conectado
  if (estado === 409) return 'conflicto';
  if (estado === 404) return 'no_existe';
  if (estado === 400 || estado === 422) return 'validacion';
  return 'servidor';
}

/** El error que devuelve la API, con su forma única (code, message, request_id, field_errors). */
export function errorDeRespuesta(estado: number, cuerpo: unknown): ApiError {
  const d = (cuerpo && typeof cuerpo === 'object' ? cuerpo : {}) as Record<string, unknown>;
  // Sin el programa (otro servidor en ese puerto) no llega el JSON de la API
  if (typeof d.code !== 'string') return new ApiError('sin_programa', sinPrograma(), { estado });
  const mensaje = typeof d.message === 'string' && d.message ? d.message : NO_COMPLETADA;
  return new ApiError(clasificar(estado, d.code), mensaje, {
    estado,
    codigo: d.code,
    campos: (d.field_errors as Record<string, unknown> | undefined) ?? null,
  });
}

export function comoApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error;
  return new ApiError('sin_programa', sinPrograma());
}
