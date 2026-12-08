import { useQuery } from '@tanstack/react-query';
import { claves } from '@/api/queryKeys';
import { useFuente } from './context';

export function useDashboard() {
  const fuente = useFuente();
  return useQuery({ queryKey: claves.dashboard, queryFn: ({ signal }) => fuente.dashboard(signal) });
}

export function useVistas() {
  const fuente = useFuente();
  return useQuery({ queryKey: claves.vistas, queryFn: ({ signal }) => fuente.vistas(signal) });
}
