// Contrato de la presentación con la API local (la única fuente de datos).
import type {
  Comida,
  ComidaCambio,
  ComidaNueva,
  Comparacion,
  Estado,
  FichaRespuesta,
  Nota,
  NotaCambio,
  NotaNueva,
  Recalculo,
  Registro,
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
  // La cabecera y el pie de la página: lo que necesitan de /dashboard, sin su cuerpo (spec 0096, P17)
  estado(signal?: AbortSignal): Promise<Estado>;
  vistas(signal?: AbortSignal): Promise<VistasRespuesta>;
  // La ficha de una actividad, al abrirla: /vistas ya no lleva la de todas (spec 0096, P33)
  ficha(id: number, signal?: AbortSignal): Promise<FichaRespuesta>;
  comparar(a: number, b: number, signal?: AbortSignal): Promise<Comparacion>;
  sincronizar(): Promise<ResultadoSync>;
  readonly notas: Apuntes<Nota, NotaNueva, NotaCambio>;
  readonly comidas: Apuntes<Comida, ComidaNueva, ComidaCambio>;
  readonly recalculo: {
    proponer(): Promise<Recalculo>;
    aplicar(): Promise<Recalculo>;
  };
  readonly seguimiento: {
    listar(signal?: AbortSignal): Promise<Registro[]>;
    guardar(registro: Registro): Promise<unknown>;
    borrar(fecha: string): Promise<unknown>;
  };
}
