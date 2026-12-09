// De dónde salen los datos: siempre de la API local (spec 0095: ya no hay snapshot ni modo sin conexión).
import { fuenteConectada } from '@/data/connected';
import type { Fuente } from '@/data/source';

declare global {
  interface Window {
    GARMIN_API_ORIGIN?: string;
  }
}

export function crearFuente(): Fuente {
  return fuenteConectada(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN);
}
