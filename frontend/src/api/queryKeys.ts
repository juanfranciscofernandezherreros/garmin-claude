export const claves = {
  dashboard: ['dashboard'] as const,
  vistas: ['vistas'] as const,
  comparacion: (a: number, b: number) => ['comparacion', a, b] as const,
  notas: ['notas'] as const,
  comidas: ['comidas'] as const,
};
