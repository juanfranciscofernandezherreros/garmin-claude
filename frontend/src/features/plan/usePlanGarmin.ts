// Consultas de la sincronización del plan y lo que hay que recargar al cambiar algo (spec 0100). Recargar no escribe.
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { claves } from '@/api/queryKeys';
import { leerDiferencias, leerEstado, leerOperaciones } from './api';

export function useEstadoGarmin() {
  return useQuery({ queryKey: claves.planGarminEstado, queryFn: ({ signal }) => leerEstado(signal) });
}

export function useDiferencias() {
  return useQuery({ queryKey: claves.planGarminDiferencias, queryFn: ({ signal }) => leerDiferencias(signal) });
}

export function useOperaciones() {
  return useQuery({ queryKey: claves.planGarminOperaciones, queryFn: ({ signal }) => leerOperaciones(signal) });
}

/** PLAN, comparación, estado e historial vuelven a leerse. */
export function useRecargaPlanGarmin() {
  const cliente = useQueryClient();
  return () =>
    Promise.all(
      [claves.vistas, claves.estado, claves.planGarmin].map((queryKey) => cliente.invalidateQueries({ queryKey })),
    );
}
