// El botón «Sincronizar» de PLAN (spec 0100): guarda en el plan lo que hay en el calendario de Garmin.
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { crearCliente, datos } from '@/api/client';
import { comoApiError } from '@/api/errors';
import { claves } from '@/api/queryKeys';
import { Button } from '@/components/ui/button';

const sincronizarPlan = () =>
  datos(
    crearCliente(window.GARMIN_API_ORIGIN ?? import.meta.env.VITE_API_ORIGIN).POST(
      '/api/v1/plan-garmin/sincronizacion',
      { body: {} },
    ),
  );

export function SincronizarPlan() {
  const cliente = useQueryClient();
  const sync = useMutation({
    mutationFn: sincronizarPlan,
    onSettled: () =>
      Promise.all([claves.vistas, claves.estado].map((queryKey) => cliente.invalidateQueries({ queryKey }))),
  });
  const r = sync.data;
  return (
    <div className="flex flex-wrap items-center gap-3 md:col-span-12">
      <Button
        className="border-[#c2410c] bg-[#c2410c] text-white disabled:opacity-60"
        disabled={sync.isPending}
        onClick={() => sync.mutate()}
      >
        {sync.isPending ? 'Sincronizando…' : 'Sincronizar'}
      </Button>
      <p role="status">
        {sync.error
          ? comoApiError(sync.error).message
          : r &&
            `${r.sesiones} de Garmin en el plan: ${r.creadas} nuevos, ${r.actualizadas} actualizados, ${r.borradas} borrados.${
              r.sinGuardar ? ` ${r.sinGuardar} sin entrenamiento o sin fecha no se guardan.` : ''
            }`}
      </p>
    </div>
  );
}
