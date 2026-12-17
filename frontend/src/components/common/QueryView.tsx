import type { ReactNode } from 'react';
import { ErrorState, LoadingSkeleton } from './States';
import { useVistas } from '@/data/queries';
import type { Vistas } from '@/api/types';
import { PanelVacio } from '@/features/cuenta/PanelVacio';

/** Estados comunes de las pestañas que pintan las vistas del backend. Con datos ya leídos, se siguen viendo.
 * Spec 0106: sin actividades o sin plan no hay vistas: se enseña cómo empezar, nunca cifras inventadas. */
export function ConVistas({ children }: { children: (vistas: Vistas, hoy: string) => ReactNode }) {
  const { data, error, refetch } = useVistas();
  if (data && data.views === null) {
    return <PanelVacio estadoDatos={data.estado_datos ?? 'sin_datos'} estadoPlan={data.estado_plan ?? 'ausente'} />;
  }
  if (data?.views) return <>{children(data.views, data.today)}</>;
  if (error) return <ErrorState error={error} onRetry={() => void refetch()} />;
  return <LoadingSkeleton />;
}
