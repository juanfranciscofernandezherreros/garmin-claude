// De dónde salen los datos: si la página lleva un snapshot dentro, no se habla con nadie.
import { fuenteConectada } from '@/data/connected';
import { fuenteSnapshot, leerSnapshot } from '@/data/snapshot';
import type { Fuente } from '@/data/source';

declare global {
  interface Window {
    GARMIN_API_ORIGIN?: string;
  }
}

export const ID_SNAPSHOT = 'garmin-snapshot';

export function crearFuente(doc: Document = document): Fuente {
  const dentro = doc.getElementById(ID_SNAPSHOT)?.textContent;
  if (dentro) return fuenteSnapshot(leerSnapshot(dentro));
  return fuenteConectada(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN);
}
