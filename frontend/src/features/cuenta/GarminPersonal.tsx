// Spec 0107: comprobar la clave personal de Garmin (solo la cuenta propietaria). Enseña si conecta, la caducidad y la
// forma de cada respuesta (nombres de campos, nunca valores). No escribe nada en la base ni en Garmin.
import { useMutation } from '@tanstack/react-query';
import { useId } from 'react';
import { comoApiError } from '@/api/errors';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';

const tarjeta = 'bg-tarjeta border-borde mt-3.5 grid gap-3 rounded-xl border p-5';

export function GarminPersonal() {
  const fuente = useFuente();
  const id = useId();
  const comprobar = useMutation({ mutationFn: () => fuente.gestion.comprobarGarmin() });
  const r = comprobar.data;
  return (
    <section className={tarjeta} aria-labelledby={`${id}-garmin`}>
      <h2 id={`${id}-garmin`} className="text-lg font-semibold">
        Garmin: clave personal
      </h2>
      <p className="text-suave">
        Comprueba que la clave personal de Garmin conecta. Solo lee de Garmin y no guarda nada.
      </p>
      <Button disabled={comprobar.isPending} onClick={() => comprobar.mutate()}>
        {comprobar.isPending ? 'Comprobando…' : 'Comprobar Garmin'}
      </Button>
      <div role="status" aria-live="polite" className="grid min-h-6 gap-2">
        {comprobar.error && <p className="text-bad">{comoApiError(comprobar.error).message}</p>}
        {r && (
          <>
            <p className={r.conecta ? 'text-ok' : 'text-bad'}>{r.mensaje}</p>
            <p className="text-suave">
              {r.caduca
                ? `La clave caduca el ${r.caduca}${r.dias != null ? ` (${r.dias} días)` : ''}.`
                : 'Sin fecha de caducidad configurada.'}{' '}
              <a className="underline" href={r.enlace} target="_blank" rel="noreferrer">
                Gestionar la clave en Garmin
              </a>
            </p>
            {Object.keys(r.formas).length > 0 && (
              <details>
                <summary className="cursor-pointer">Formas de las respuestas (sin valores)</summary>
                <pre className="bg-fondo mt-2 max-h-96 overflow-auto rounded-lg p-3 text-xs break-words whitespace-pre-wrap">
                  {JSON.stringify(r.formas, null, 1)}
                </pre>
              </details>
            )}
          </>
        )}
      </div>
    </section>
  );
}
