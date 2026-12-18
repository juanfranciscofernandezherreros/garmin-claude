import { MutationCache, QueryCache, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, type ReactNode } from 'react';
import { ApiError } from '@/api/errors';
import { FuenteContext } from '@/data/context';
import type { Fuente } from '@/data/source';

// Spec 0106 (T034): sesión caducada o revocada (401). Se vacía todo lo leído y se vuelve a la entrada con una carga
// nueva de la página: nada de la sesión anterior (consultas, ETag, respuestas tardías) sobrevive en memoria.
export function salirDeLaSesion(cliente: QueryClient, ir: (ruta: string) => void = (r) => window.location.assign(r)) {
  void cliente.cancelQueries();
  cliente.clear();
  ir('/');
}

const sinSesion = (error: unknown) => error instanceof ApiError && error.estado === 401;

export function crearQueryClient() {
  const cliente: QueryClient = new QueryClient({
    queryCache: new QueryCache({ onError: (e) => sinSesion(e) && salirDeLaSesion(cliente) }),
    mutationCache: new MutationCache({ onError: (e) => sinSesion(e) && salirDeLaSesion(cliente) }),
    defaultOptions: {
      queries: {
        // Cambiar de pestaña no vuelve a pedir lo que se acaba de leer
        staleTime: 30_000,
        refetchOnWindowFocus: false,
        // Solo se reintenta lo que puede arreglarse solo
        retry: (veces, error) =>
          veces < 1 && !sinSesion(error) && (!(error instanceof ApiError) || error.clase === 'servidor'),
      },
      mutations: { retry: false },
    },
  });
  return cliente;
}

export function Providers({ fuente, children }: { fuente: Fuente; children: ReactNode }) {
  const [cliente] = useState(crearQueryClient);
  return (
    <FuenteContext.Provider value={fuente}>
      <QueryClientProvider client={cliente}>{children}</QueryClientProvider>
    </FuenteContext.Provider>
  );
}
