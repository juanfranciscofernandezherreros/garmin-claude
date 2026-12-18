export const claves = {
  estado: ['estado'] as const,
  vistas: ['vistas'] as const,
  ficha: (id: number) => ['ficha', id] as const,
  comparacion: (a: number, b: number) => ['comparacion', a, b] as const,
  notas: ['notas'] as const,
  comidas: ['comidas'] as const,
  seguimiento: ['seguimiento'] as const,
  pendientes: ['publicaciones-pendientes'] as const,
  cuenta: ['cuenta'] as const,
  borrador: ['plan-borrador'] as const,
};
