// Publicaciones que quedaron sin resolver o sin programar, recuperadas de este ordenador (spec 0099).
import { useRef, useState } from 'react';
import { comoApiError } from '@/api/errors';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import { fDiaLargo } from '@/utils/format';
import { reprogramarSesion, type Pendiente } from './api';
import { usePendientes, useRecarga } from './usePublicaciones';

const TITULO: Record<Pendiente['estado'], string> = {
  en_progreso: 'En curso',
  creado_sin_programar: 'Creada, sin programar',
  resultado_desconocido: 'Resultado desconocido',
};

export function Pendientes() {
  const { data } = usePendientes();
  const { recargar, fallo } = useRecarga();
  const [enviando, setEnviando] = useState('');
  const [aviso, setAviso] = useState('');
  const enCurso = useRef(false);
  const lista = data?.pendientes ?? [];

  const reprogramar = async (clave: string) => {
    if (enCurso.current) return;
    enCurso.current = true;
    setEnviando(clave);
    setAviso('');
    try {
      const r = await reprogramarSesion(clave);
      setAviso(r.aviso ?? r.mensaje);
    } catch (e) {
      setAviso(comoApiError(e).message);
    } finally {
      await recargar();
      enCurso.current = false;
      setEnviando('');
    }
  };

  if (!lista.length && !aviso && !fallo) return null;
  return (
    <Card title="Publicaciones pendientes" className="md:col-span-12">
      {aviso && (
        <p role="status" className="mb-2">
          {aviso}
        </p>
      )}
      <ul className="flex flex-col gap-2">
        {lista.map((p) => (
          <li key={p.idempotencyKey} className="border-warn rounded-lg border p-3">
            <p className="font-semibold break-words">
              {p.nombre ?? 'Detalle original no disponible'} ·{' '}
              {p.incierta && p.estado === 'creado_sin_programar' ? 'Creada, programación sin confirmar' : TITULO[p.estado]}
            </p>
            {p.fechaProgramada && <p className="text-suave text-sm">{fDiaLargo(p.fechaProgramada)}</p>}
            <p>{p.mensaje}</p>
            {p.puedeReprogramar && (
              <Button
                className="mt-2"
                disabled={enviando !== ''}
                onClick={() => void reprogramar(p.idempotencyKey)}
              >
                {enviando === p.idempotencyKey ? 'Programando…' : 'Reintentar la programación'}
              </Button>
            )}
          </li>
        ))}
      </ul>
      {fallo && <p className="text-warn mt-2">No se han podido recargar los datos.</p>}
      <Button className="mt-2" onClick={() => void recargar()}>
        Recargar datos
      </Button>
    </Card>
  );
}
