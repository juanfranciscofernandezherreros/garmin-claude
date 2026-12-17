// Fichas abiertas por la dirección (?sesion= o ?actividad=): sirven desde cualquier pestaña y se cierran con «atrás».
import { ActivityDetail } from '@/features/actividad/ActivityDetailPage';
import { useVistas } from '@/data/queries';
import { FichaSesion } from './FichaSesion';
import { useFicha } from './useFicha';

export function Fichas() {
  const { sesion, actividad, cerrar } = useFicha();
  const { data } = useVistas();
  if (!data?.views) return null; // spec 0106: sin vistas (cuenta nueva) no hay fichas
  if (actividad != null) return <ActivityDetail v={data.views} id={Number(actividad)} onClose={cerrar} />;
  if (sesion) return <FichaSesion v={data.views} fecha={sesion} />;
  return null;
}
