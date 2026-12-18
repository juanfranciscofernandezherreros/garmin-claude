import type { ReactNode } from 'react';
import { Link } from 'react-router';
import { ErrorState, LoadingSkeleton } from './States';
import { useVistas } from '@/data/queries';
import type { Vistas, VistasParciales } from '@/api/types';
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

/** Spec 0106 (P6): las pestañas que no dependen del plan (Actividad, Peso, Seguimiento). Con las vistas completas,
 * como siempre; sin plan o sin actividades, con las parciales del backend y un aviso de lo que falta. `completas` es
 * null en ese caso: lo que depende del plan no se pinta. */
export function ConParciales({
  children,
}: {
  children: (vistas: VistasParciales, hoy: string, completas: Vistas | null) => ReactNode;
}) {
  const { data, error, refetch } = useVistas();
  if (data?.views) return <>{children(data.views, data.today, data.views)}</>;
  if (data?.parciales) {
    return (
      <>
        <AvisoParcial sinPlan={data.estado_plan === 'ausente'} />
        {children(data.parciales, data.today, null)}
      </>
    );
  }
  if (data && data.views === null) {
    return <PanelVacio estadoDatos={data.estado_datos ?? 'sin_datos'} estadoPlan={data.estado_plan ?? 'ausente'} />;
  }
  if (error) return <ErrorState error={error} onRetry={() => void refetch()} />;
  return <LoadingSkeleton />;
}

function AvisoParcial({ sinPlan }: { sinPlan: boolean }) {
  return (
    <p role="status" className="bg-tarjeta border-borde text-suave mt-3.5 rounded-xl border px-4 py-3 text-sm">
      {sinPlan ? (
        <>
          Todavía no tienes plan: aquí ves tus datos, y lo que depende del plan aparecerá cuando lo publiques en{' '}
          <Link className="text-acento underline" to="/plan">
            Plan
          </Link>
          .
        </>
      ) : (
        'Aún no tienes actividades: lo que depende de ellas aparecerá cuando las haya.'
      )}
    </p>
  );
}
