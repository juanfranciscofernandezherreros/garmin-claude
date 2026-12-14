// Progreso y resultado de cada operación (spec 0100). Nada se reenvía solo.
import type { Operacion } from './api';
import { fDiaLargo } from '@/utils/format';

export const ACCION: Record<Operacion['accion'], string> = {
  crear: 'Crear',
  actualizar: 'Actualizar',
  cancelar: 'Borrar',
};
export const DIRECCION: Record<Operacion['direccion'], string> = { a_garmin: 'en Garmin', a_plan: 'en el plan' };
export const ESTADO: Record<Operacion['estado'], string> = {
  pendiente: 'Pendiente de confirmar',
  confirmada: 'Confirmada',
  en_curso: 'En curso',
  aplicada: 'Aplicada',
  rechazada: 'Rechazada: no se escribió',
  error: 'Error: no se escribió',
  incierta: 'Resultado incierto',
  resuelta: 'Resuelta',
};

export const textoOperacion = (o: Pick<Operacion, 'accion' | 'direccion'>) =>
  // Las operaciones antiguas sobre Garmin no borraban: cambiaban el nombre.
  o.accion === 'cancelar' && o.direccion === 'a_garmin'
    ? 'Marcar como cancelada en Garmin'
    : `${ACCION[o.accion]} ${DIRECCION[o.direccion]}`;

export function DatosOperacion({ o }: { o: Operacion }) {
  return (
    <>
      <p className="font-semibold break-words">
        {o.titulo} · {textoOperacion(o)}
      </p>
      <p className="text-suave text-sm">
        {fDiaLargo(o.fecha)} · {ESTADO[o.estado]}
      </p>
      {o.resultado && <p className="break-words">{o.resultado}</p>}
    </>
  );
}

export function EstadoSincronizacion({ enviando, resultados }: { enviando: boolean; resultados: Operacion[] }) {
  if (!enviando && !resultados.length) return null;
  return (
    <div role="status" className="mt-3">
      {enviando ? (
        <p>Aplicando los cambios confirmados…</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {resultados.map((o) => (
            <li key={o.id} className="border-borde rounded-lg border p-3">
              <DatosOperacion o={o} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
