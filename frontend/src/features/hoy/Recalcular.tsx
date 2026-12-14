import { useMutation, useQueryClient } from '@tanstack/react-query';
import { RefreshCw } from 'lucide-react';
import { comoApiError } from '@/api/errors';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { cn } from '@/utils/cn';
import { fD, fR } from '@/utils/format';

/** Sincroniza, propone las dos semanas siguientes con reglas fijas y solo cambia algo al aceptar (spec 0103). */
export function Recalcular() {
  const fuente = useFuente();
  const cliente = useQueryClient();
  const proponer = useMutation({
    mutationFn: async () => {
      // Sin Garmin se calcula con lo guardado, y se dice
      const sinSync = await fuente.sincronizar().then(
        () => false,
        () => true,
      );
      return { ...(await fuente.recalculo.proponer()), sinSync };
    },
    onSettled: () => cliente.invalidateQueries(),
  });
  const aplicar = useMutation({
    mutationFn: () => fuente.recalculo.aplicar(),
    onSuccess: () => proponer.reset(),
    onSettled: () => cliente.invalidateQueries(),
  });
  const p = proponer.data;
  const error = proponer.error ?? aplicar.error;
  const ocupado = proponer.isPending || aplicar.isPending;

  return (
    <div className="md:col-span-12">
      <button
        type="button"
        disabled={ocupado}
        onClick={() => {
          aplicar.reset();
          proponer.mutate();
        }}
        className="flex w-full items-center justify-center gap-3 rounded-2xl px-5 py-4 text-lg font-bold text-white shadow-lg disabled:opacity-70"
        style={{ background: 'linear-gradient(90deg, #c2410c, #be185d)' }}
      >
        <RefreshCw className={cn('size-6', ocupado && 'animate-spin')} aria-hidden="true" />
        {proponer.isPending ? 'Sincronizando y calculando…' : aplicar.isPending ? 'Cambiando el plan…' : 'Recalcular'}
      </button>
      {error && (
        <p role="alert" className="text-warn mt-2">
          No se ha podido. {comoApiError(error).message}
        </p>
      )}
      {aplicar.data && (
        <p role="status" className="mt-2">
          Hecho: {aplicar.data.cambios.length} días cambiados.
          {aplicar.data.garmin_fallos > 0 && ` En Garmin han fallado ${aplicar.data.garmin_fallos}.`}
        </p>
      )}
      {p && (
        <Card className="mt-3">
          <p role="status">
            {p.sinSync && 'No he podido sincronizar: uso lo último guardado. '}
            {p.motivo}
          </p>
          {p.estado === 'sin_cambios' && <p className="mt-2 font-semibold">Todo cuadra: no hay que cambiar nada.</p>}
          {p.cambios.length > 0 && (
            <>
              <ul className="mt-2">
                {p.cambios.map((c) => (
                  <li key={c.fecha} className="border-borde border-b py-1.5">
                    <b>{fD(c.fecha)}</b> · <s className="text-suave">{c.antes}</s> → {c.despues} ({fR(c.km_antes)} →{' '}
                    {fR(c.km_despues)} km)
                  </li>
                ))}
              </ul>
              <div className="mt-3 flex flex-wrap gap-2">
                <Button variante="principal" disabled={ocupado} onClick={() => aplicar.mutate()}>
                  Aceptar y actualizar Garmin
                </Button>
                <Button disabled={ocupado} onClick={() => proponer.reset()}>
                  Dejarlo como está
                </Button>
              </div>
            </>
          )}
        </Card>
      )}
    </div>
  );
}
