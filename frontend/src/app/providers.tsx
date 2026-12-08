import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, type ReactNode } from 'react';
import { ApiError } from '@/api/errors';
import { FuenteContext } from '@/data/context';
import type { Fuente } from '@/data/source';

export function crearQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Cambiar de pestaña no vuelve a pedir lo que se acaba de leer
        staleTime: 30_000,
        refetchOnWindowFocus: false,
        // Solo se reintenta lo que puede arreglarse solo
        retry: (veces, error) => veces < 1 && (!(error instanceof ApiError) || error.clase === 'servidor'),
      },
      mutations: { retry: false },
    },
  });
}

export function Providers({ fuente, children }: { fuente: Fuente; children: ReactNode }) {
  const [cliente] = useState(crearQueryClient);
  return (
    <FuenteContext.Provider value={fuente}>
      <QueryClientProvider client={cliente}>{children}</QueryClientProvider>
    </FuenteContext.Provider>
  );
}
