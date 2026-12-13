// Lo que queda por resolver y la recarga de lo que cambia al publicar (spec 0099). Recargar nunca publica.
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { claves } from '@/api/queryKeys';
import { listarPendientes } from './api';

export function usePendientes() {
  return useQuery({ queryKey: claves.pendientes, queryFn: ({ signal }) => listarPendientes(signal) });
}

export function useRecarga() {
  const cliente = useQueryClient();
  const [fallo, setFallo] = useState(false);
  const recargar = async () => {
    setFallo(false);
    try {
      await Promise.all(
        [claves.vistas, claves.estado, claves.pendientes].map((queryKey) =>
          cliente.invalidateQueries({ queryKey }, { throwOnError: true }),
        ),
      );
    } catch {
      setFallo(true);
    }
  };
  return { recargar, fallo };
}
