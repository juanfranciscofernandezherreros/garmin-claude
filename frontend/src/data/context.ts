import { createContext, useContext } from 'react';
import type { Fuente } from './source';

export const FuenteContext = createContext<Fuente | null>(null);

export function useFuente(): Fuente {
  const fuente = useContext(FuenteContext);
  if (!fuente) throw new Error('Falta el proveedor de datos');
  return fuente;
}
