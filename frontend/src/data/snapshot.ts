// Proveedor sin conexión: lee lo que va dentro de la página y no hace ninguna petición.
import { ApiError, REQUIERE_CONEXION } from '@/api/errors';
import type { Dashboard, VistasRespuesta } from '@/api/types';
import type { Fuente } from './source';

export type Snapshot = { dashboard: Dashboard; vistas: VistasRespuesta };

const sinConexion = () => Promise.reject(new ApiError('sin_conexion_snapshot', REQUIERE_CONEXION));
const sinApuntes = { listar: sinConexion, crear: sinConexion, editar: sinConexion, borrar: sinConexion };

export function leerSnapshot(texto: string): Snapshot {
  const s = JSON.parse(texto) as Partial<Snapshot>;
  if (!s.dashboard?.data || !s.vistas?.views) {
    throw new Error('El snapshot está incompleto: vuelve a generar el dashboard.');
  }
  return s as Snapshot;
}

export function fuenteSnapshot(snapshot: Snapshot): Fuente {
  return {
    modo: 'snapshot',
    generado: snapshot.dashboard.generated_at,
    dashboard: () => Promise.resolve(snapshot.dashboard),
    vistas: () => Promise.resolve(snapshot.vistas),
    comparar: sinConexion,
    sincronizar: sinConexion,
    notas: sinApuntes,
    comidas: sinApuntes,
  };
}
