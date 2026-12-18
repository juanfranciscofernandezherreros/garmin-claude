// Contrato de la presentación con la API local (la única fuente de datos).
import type {
  Comida,
  ComidaCambio,
  ComidaNueva,
  Borrador,
  Comparacion,
  ComprobacionGarmin,
  Cuenta,
  CuentaCambio,
  Estado,
  FichaRespuesta,
  Nota,
  NotaCambio,
  NotaNueva,
  PaginaExportacion,
  Recalculo,
  Registro,
  ResultadoSync,
  SeccionPlan,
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
  // Spec 0106: la cuenta propia y el borrador del plan. Null si no hay borrador.
  cuenta(signal?: AbortSignal): Promise<Cuenta>;
  readonly gestion: {
    cambiar(cambio: CuentaCambio): Promise<Cuenta>;
    privacidad(finalidad: 'cuenta' | 'salud', aceptada: boolean, version: string): Promise<Cuenta>;
    exportar(cursor?: string): Promise<PaginaExportacion>;
    eliminar(confirmacion: string, clave: string): Promise<unknown>;
    // Spec 0107: solo la cuenta propietaria; no escribe nada
    comprobarGarmin(): Promise<ComprobacionGarmin>;
  };
  readonly borrador: {
    leer(signal?: AbortSignal): Promise<Borrador | null>;
    poner(seccion: SeccionPlan, clave: string, datos: unknown, version: number): Promise<Borrador>;
    quitar(seccion: SeccionPlan, clave: string, version: number): Promise<Borrador>;
    borrar(version: number): Promise<unknown>;
    publicar(versionBorrador: number): Promise<unknown>;
  };
  readonly seguimiento: {
    listar(signal?: AbortSignal): Promise<Registro[]>;
    guardar(registro: Registro): Promise<unknown>;
    borrar(fecha: string): Promise<unknown>;
  };
}
