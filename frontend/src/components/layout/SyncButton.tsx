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
    <div className="fixed right-4 bottom-4 z-20 flex max-w-[calc(100vw-2rem)] items-center gap-2">
      <p
        role="status"
        className={cn('bg-tarjeta border-borde rounded-lg border px-3 py-2 text-sm', !mensaje && 'sr-only')}
      >
        {mensaje}
      </p>
      <button
        type="button"
        onClick={() => sync.mutate()}
        disabled={sync.isPending}
        aria-label="Sincronizar con Garmin"
        title="Sincronizar con Garmin"
        className="bg-acento text-sobre-acento shrink-0 rounded-full p-3.5 shadow-lg"
      >
        <RefreshCw className={cn('size-6', sync.isPending && 'animate-spin')} aria-hidden="true" />
      </button>
    </div>
  );
}
