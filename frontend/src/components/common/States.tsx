import type { ReactNode } from 'react';
import { ApiError, comoApiError, tituloSinPrograma } from '@/api/errors';
import { Button } from '@/components/ui/button';

export function LoadingSkeleton() {
  return (
    <div role="status" className="mt-3.5 grid gap-3">
      <span className="sr-only">Cargando…</span>
      {[0, 1, 2].map((i) => (
        <div key={i} className="bg-tarjeta border-borde h-28 animate-pulse rounded-xl border" />
      ))}
    </div>
  );
}

export function EmptyState({ children }: { children: ReactNode }) {
  return <p className="text-suave p-6 text-center">{children}</p>;
}

const TITULOS: Partial<Record<ApiError['clase'], string>> = {
  sin_base: 'La base de datos no está disponible',
  sin_datos: 'Todavía no hay datos',
};

/** Spec 0106: una cuenta nueva sin conexión con Garmin. No es un fallo: se explica, sin «Reintentar». */
export function SinGarmin() {
  return (
    <section role="status" className="bg-tarjeta border-borde mt-3.5 rounded-xl border p-5">
      <h2 className="text-lg font-semibold">Tu cuenta todavía no está conectada a Garmin</h2>
      <p className="text-suave mt-2">
        Cuando se active la conexión con Garmin Connect para tu cuenta, aquí verás tus actividades, tu plan y tu
        progreso. No tienes que hacer nada más por ahora.
      </p>
    </section>
  );
}

export function ErrorState({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const e = comoApiError(error);
  if (e.clase === 'sin_garmin') return <SinGarmin />;
  return (
    <div role="alert" className="border-bad bg-tarjeta mt-3.5 rounded-xl border p-4">
      <h2 className="font-semibold">
        {e.clase === 'sin_programa' ? tituloSinPrograma() : (TITULOS[e.clase] ?? 'No se han podido leer los datos')}
      </h2>
      <p className="text-suave mt-1">{e.message}</p>
      {onRetry && (
        <Button className="mt-3" onClick={onRetry}>
          Reintentar
        </Button>
      )}
    </div>
  );
}
