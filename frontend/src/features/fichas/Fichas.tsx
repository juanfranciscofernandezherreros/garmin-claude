// Fichas abiertas por la dirección (?sesion= o ?actividad=): sirven desde cualquier pestaña y se cierran con «atrás».
import { ActivityDetail } from '@/features/actividad/ActivityDetailPage';
import { useVistas } from '@/data/queries';
import { FichaSesion } from './FichaSesion';
import { useFicha } from './useFicha';

export function Fichas() {
  const { sesion, actividad, cerrar } = useFicha();
  const { data } = useVistas();
  // Spec 0106: sin plan, solo las fichas de actividades (vistas parciales); sin nada, ninguna
  const conActividad = data?.views ?? data?.parciales;
  if (actividad != null && conActividad)
    return <ActivityDetail v={conActividad} id={Number(actividad)} onClose={cerrar} />;
  if (sesion && data?.views) return <FichaSesion v={data.views} fecha={sesion} />;
  return null;
}
