import type { ReactNode } from 'react';
import { ErrorState, LoadingSkeleton } from './States';
import { useVistas } from '@/data/queries';
import type { Vistas } from '@/api/types';

/** Estados comunes de las pestañas que pintan las vistas del backend. Con datos ya leídos, se siguen viendo. */
export function ConVistas({ children }: { children: (vistas: Vistas, hoy: string) => ReactNode }) {
  const { data, error, refetch } = useVistas();
  if (data) return <>{children(data.views, data.today)}</>;
  if (error) return <ErrorState error={error} onRetry={() => void refetch()} />;
  return <LoadingSkeleton />;
}
