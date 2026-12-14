export const claves = {
  estado: ['estado'] as const,
  vistas: ['vistas'] as const,
  ficha: (id: number) => ['ficha', id] as const,
  comparacion: (a: number, b: number) => ['comparacion', a, b] as const,
  notas: ['notas'] as const,
  comidas: ['comidas'] as const,
  pendientes: ['publicaciones-pendientes'] as const,
  // Sincronización del plan con Garmin (spec 0100): invalidar `planGarmin` alcanza a las tres consultas
  planGarmin: ['plan-garmin'] as const,
  planGarminEstado: ['plan-garmin', 'estado'] as const,
  planGarminDiferencias: ['plan-garmin', 'diferencias'] as const,
  planGarminOperaciones: ['plan-garmin', 'operaciones'] as const,
};
