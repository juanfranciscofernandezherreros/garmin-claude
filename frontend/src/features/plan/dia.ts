// Textos de las sesiones de un día (spec 0099). Solo formato: qué hay y qué está hecho lo decide el backend.
import type { Esquemas } from '@/api/types';

export type Entrada = Esquemas['SesionPlanDia'];

export const CUMPLIMIENTO: Record<Entrada['cumplimiento'], string> = {
  hecho: 'Hecho',
  pendiente: 'Pendiente',
  no_hecho: 'No hecho',
  sin_asignar: 'Sin asignar: no se sabe qué actividad corresponde',
  no_cuenta: '',
};

/** Lo que no consta programado, en corto. */
export const PENDIENTE: Partial<Record<Entrada['estado'], string>> = {
  creada_sin_programar: 'sin programar',
  programacion_incierta: 'programación sin confirmar',
  resultado_desconocido: 'resultado desconocido',
};

/** La fuerza del plan va como actividad aparte de la carrera: no viene de Garmin. */
export const esFuerza = (e: { id: string }) => e.id.startsWith('fuerza-');

export const procedencia = (e: Entrada) => (e.origen === 'base' || esFuerza(e) ? 'Plan' : 'Garmin');

/** Las sesiones que cuentan como entrenamiento: el descanso y el libre son solo contexto. */
export const entrenamientos = (sesiones: Entrada[]) => sesiones.filter((s) => s.cumplimiento !== 'no_cuenta');
