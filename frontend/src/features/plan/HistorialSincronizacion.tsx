// Historial de operaciones y lo que se puede recuperar (spec 0100): reintentar solo lo rechazado, comprobar o apuntar
// lo incierto. Ninguna de estas acciones reenvía nada sin una confirmación nueva.
import { useRef, useState } from 'react';
import { comoApiError } from '@/api/errors';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import {
  confirmarSincronizacion,
  reintentarOperacion,
  resolverOperacion,
  type Operacion,
  type Resolucion,
} from './api';
import { DatosOperacion } from './EstadoSincronizacion';
import { DialogoConfirmacion } from './SincronizarPlanGarmin';
import { useOperaciones, useRecargaPlanGarmin } from './usePlanGarmin';

export function HistorialSincronizacion() {
  const { data, error } = useOperaciones();
  const recargar = useRecargaPlanGarmin();
  const [aviso, setAviso] = useState('');
  const [ocupado, setOcupado] = useState(false);
  const [porConfirmar, setPorConfirmar] = useState<Operacion[] | null>(null);
  const enCurso = useRef(false);
  const lista = data?.operaciones ?? [];

  const hacer = async (accion: () => Promise<unknown>) => {
    if (enCurso.current) return;
    enCurso.current = true;
    setOcupado(true);
    setAviso('');
    try {
      await accion();
    } catch (e) {
      setAviso(comoApiError(e).message);
    } finally {
      await recargar();
      enCurso.current = false;
      setOcupado(false);
    }
  };
  const resolver = (o: Operacion, cuerpo: Resolucion) => void hacer(() => resolverOperacion(o.id, cuerpo));

  return (
    <Card title="Historial de sincronización" id="garmin-historial" className="md:col-span-12">
      {error && <p className="text-warn">{comoApiError(error).message}</p>}
      {aviso && (
        <p role="status" className="mb-2">
          {aviso}
        </p>
      )}
      {!lista.length && !error && <p className="text-suave">Todavía no hay ninguna operación.</p>}
      <ul className="flex flex-col gap-2">
        {lista.map((o) => (
          <li key={o.id} className="border-borde rounded-lg border p-3">
            <DatosOperacion o={o} />
            <div className="mt-2 flex flex-wrap gap-2 empty:hidden">
              {o.estado === 'rechazada' && (
                <Button disabled={ocupado} onClick={() => void hacer(() => reintentarOperacion(o.id))}>
                  Reintentar
                </Button>
              )}
              {o.estado === 'pendiente' && (
                <Button disabled={ocupado} onClick={() => setPorConfirmar([o])}>
                  Revisar y confirmar
                </Button>
              )}
              {o.estado === 'incierta' && (
                <>
                  <Button disabled={ocupado} onClick={() => resolver(o, { modo: 'consultar' })}>
                    Comprobar en Garmin
                  </Button>
                  <Button disabled={ocupado} onClick={() => resolver(o, { modo: 'manual', resultado: 'aplicada' })}>
                    Está aplicada
                  </Button>
                  <Button disabled={ocupado} onClick={() => resolver(o, { modo: 'manual', resultado: 'no_aplicada' })}>
                    No está aplicada
                  </Button>
                </>
              )}
            </div>
          </li>
        ))}
      </ul>
      <DialogoConfirmacion
        operaciones={porConfirmar}
        onCancel={() => setPorConfirmar(null)}
        onConfirm={() => {
          const ops = porConfirmar ?? [];
          setPorConfirmar(null);
          void hacer(() =>
            confirmarSincronizacion(
              ops.map((o) => o.id),
              ops.filter((o) => o.direccion === 'a_garmin').length,
            ),
          );
        }}
      />
    </Card>
  );
}
