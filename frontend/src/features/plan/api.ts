// Las llamadas de la sincronización del plan con Garmin (spec 0100). Solo confirmar escribe en Garmin.
import { crearCliente, datos } from '@/api/client';
import type { components } from '@/api/generated/schema';

type Esquemas = components['schemas'];
export type SesionGarmin = Esquemas['SesionGarmin'];
export type Diferencia = Esquemas['DiferenciaPlan'];
export type Comparacion = Esquemas['ComparacionPlan'];
export type Operacion = Esquemas['OperacionPlan'];
export type Preparacion = Esquemas['ResultadoPreparacion'];
export type Seleccion = Esquemas['Seleccion'];
export type Decision = Seleccion['decision'];
export type Intervalo = Esquemas['Intervalo'];
export type Resolucion = Esquemas['Resolucion'];

const cliente = () => crearCliente(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN);

export function leerEstado(signal?: AbortSignal) {
  return datos(cliente().GET('/api/v1/plan-garmin/estado', { signal }));
}

/** Lee el calendario de Garmin y guarda una copia en este ordenador. No escribe en Garmin. */
export function descargarPlan(intervalo: Intervalo) {
  return datos(cliente().POST('/api/v1/plan-garmin/descarga', { body: intervalo }));
}

export function leerDiferencias(signal?: AbortSignal) {
  return datos(cliente().GET('/api/v1/plan-garmin/diferencias', { signal }));
}

export function compararPlan(intervalo: Intervalo) {
  return datos(cliente().POST('/api/v1/plan-garmin/comparacion', { body: intervalo }));
}

/** Dice qué se haría. No llama a Garmin. */
export function prepararSincronizacion(selecciones: Seleccion[]) {
  return datos(cliente().POST('/api/v1/plan-garmin/sincronizacion/preparar', { body: { selecciones } }));
}

/** La única llamada que escribe: lleva las operaciones y cuántas escrituras en Garmin se han visto. */
export function confirmarSincronizacion(operaciones: string[], escriturasGarmin: number) {
  return datos(
    cliente().POST('/api/v1/plan-garmin/sincronizacion/confirmar', {
      body: { operaciones, escriturasGarmin, confirmada: true },
    }),
  );
}

export function leerOperaciones(signal?: AbortSignal) {
  return datos(cliente().GET('/api/v1/plan-garmin/operaciones', { signal }));
}

/** Consulta o apunta lo comprobado: no reenvía nada. */
export function resolverOperacion(idOperacion: string, cuerpo: Resolucion) {
  return datos(
    cliente().POST('/api/v1/plan-garmin/operaciones/{idOperacion}/resolver', {
      params: { path: { idOperacion } },
      body: cuerpo,
    }),
  );
}

/** Lo rechazado vuelve a «pendiente»; hay que confirmarlo otra vez. */
export function reintentarOperacion(idOperacion: string) {
  return datos(
    cliente().POST('/api/v1/plan-garmin/operaciones/{idOperacion}/reintentar', {
      params: { path: { idOperacion } },
    }),
  );
}
