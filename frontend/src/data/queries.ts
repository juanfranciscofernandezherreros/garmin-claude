import { useQuery } from '@tanstack/react-query';
import { claves } from '@/api/queryKeys';
import { useFuente } from './context';

export function useEstado() {
  const fuente = useFuente();
  return useQuery({ queryKey: claves.estado, queryFn: ({ signal }) => fuente.estado(signal) });
}

export function useDetalleActividad(id: number) {
  const fuente = useFuente();
  return useQuery({ queryKey: claves.ficha(id), queryFn: ({ signal }) => fuente.ficha(id, signal) });
}

export function useVistas() {
  const fuente = useFuente();
  return useQuery({ queryKey: claves.vistas, queryFn: ({ signal }) => fuente.vistas(signal) });
}
