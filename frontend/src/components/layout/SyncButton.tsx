import { useMutation, useQueryClient } from '@tanstack/react-query';
import { RefreshCw } from 'lucide-react';
import { comoApiError } from '@/api/errors';
import { useFuente } from '@/data/context';
import { cn } from '@/utils/cn';

/** La sincronización solo se lanza al pulsar; nunca al cambiar de pestaña. */
export function SyncButton() {
  const fuente = useFuente();
  const cliente = useQueryClient();
  const sync = useMutation({
    mutationFn: () => fuente.sincronizar(),
    onSuccess: () => cliente.invalidateQueries(),
  });
  const mensaje = sync.isPending
    ? 'Sincronizando con Garmin… Puede tardar un minuto.'
    : sync.error
      ? comoApiError(sync.error).message
      : sync.data
        ? `Sincronizado${sync.data.resumen.replace(/^Sync OK/, '')}`
        : '';
  return (
    <>
      <button
        type="button"
        onClick={() => sync.mutate()}
        disabled={sync.isPending}
        aria-label="Sincronizar con Garmin"
        title="Sincronizar con Garmin"
        className="bg-boton inline-flex shrink-0 items-center gap-2 rounded-[10px] px-3 py-2 text-sm font-semibold text-white shadow-[0_6px_16px_-6px_var(--btn)] sm:px-4"
      >
        <RefreshCw className={cn('size-4', sync.isPending && 'animate-spin')} aria-hidden="true" />
        <span className="hidden sm:inline">Sincronizar Garmin</span>
      </button>
      <p
        role="status"
        className={cn(
          'bg-tarjeta border-borde shadow-tarjeta fixed top-16 right-4 z-30 max-w-[min(26rem,calc(100vw-2rem))] rounded-lg border px-3 py-2 text-sm',
          !mensaje && 'sr-only',
        )}
      >
        {mensaje}
      </p>
    </>
  );
}
