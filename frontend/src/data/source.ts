// Contrato común de la presentación: la misma interfaz con la API local o con un snapshot.
import type {
  Comida,
  ComidaCambio,
  ComidaNueva,
  Comparacion,
  Dashboard,
  Nota,
  NotaCambio,
  NotaNueva,
  ResultadoSync,
  VistasRespuesta,
} from '@/api/types';

export interface Apuntes<T, Nuevo, Cambio> {
  listar(signal?: AbortSignal): Promise<T[]>;
  crear(datos: Nuevo): Promise<unknown>;
  editar(id: number, datos: Cambio): Promise<unknown>;
  borrar(id: number): Promise<unknown>;
}

export interface Fuente {
  readonly modo: 'conectado' | 'snapshot';
  /** Fecha de generación del snapshot; null con la API. */
  readonly generado: string | null;
  dashboard(signal?: AbortSignal): Promise<Dashboard>;
  vistas(signal?: AbortSignal): Promise<VistasRespuesta>;
  comparar(a: number, b: number, signal?: AbortSignal): Promise<Comparacion>;
  sincronizar(): Promise<ResultadoSync>;
  readonly notas: Apuntes<Nota, NotaNueva, NotaCambio>;
  readonly comidas: Apuntes<Comida, ComidaNueva, ComidaCambio>;
}
