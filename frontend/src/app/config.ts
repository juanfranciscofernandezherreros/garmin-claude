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
  // La compilación sin conexión no lleva el cliente de la API: el fichero y la APK no pueden llamar a nadie
  if (import.meta.env.MODE === 'offline') throw new Error('La página no lleva datos: vuelve a generar el dashboard.');
  return fuenteConectada(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN);
}
