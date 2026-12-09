// Contrato de la presentación con la API local (la única fuente de datos).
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
  dashboard(signal?: AbortSignal): Promise<Dashboard>;
  vistas(signal?: AbortSignal): Promise<VistasRespuesta>;
  comparar(a: number, b: number, signal?: AbortSignal): Promise<Comparacion>;
  sincronizar(): Promise<ResultadoSync>;
  readonly notas: Apuntes<Nota, NotaNueva, NotaCambio>;
  readonly comidas: Apuntes<Comida, ComidaNueva, ComidaCambio>;
}
