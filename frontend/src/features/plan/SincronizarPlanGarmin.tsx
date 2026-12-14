// Contador de lo elegido, resumen previo y confirmación (spec 0100). Preparar no llama a Garmin; confirmar es lo único
// que escribe, y dice antes cuántas escrituras son.
import * as Dialog from '@radix-ui/react-dialog';
import { useRef, useState } from 'react';
import { comoApiError } from '@/api/errors';
import { Button } from '@/components/ui/button';
import { fDiaLargo } from '@/utils/format';
import { confirmarSincronizacion, prepararSincronizacion, type Operacion, type Seleccion } from './api';
import { EstadoSincronizacion, textoOperacion } from './EstadoSincronizacion';
import { useRecargaPlanGarmin } from './usePlanGarmin';

const escrituras = (n: number) => (n === 1 ? '1 escritura en Garmin' : `${n} escrituras en Garmin`);

export function DialogoConfirmacion({
  operaciones,
  bloqueos = [],
  onConfirm,
  onCancel,
}: {
  operaciones: Operacion[] | null;
  bloqueos?: string[];
  onConfirm(): void;
  onCancel(): void;
}) {
  const enGarmin = operaciones?.filter((o) => o.direccion === 'a_garmin').length ?? 0;
  return (
    <Dialog.Root open={operaciones !== null} onOpenChange={(v) => !v && onCancel()}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-40 bg-black/45" />
        <Dialog.Content className="bg-tarjeta text-texto border-borde fixed top-1/2 left-1/2 z-50 max-h-[85vh] w-[min(520px,92vw)] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl border p-4">
          <Dialog.Title className="text-base font-semibold">Confirmar la sincronización</Dialog.Title>
          <Dialog.Description className="text-suave mt-2">
            Se van a aplicar {operaciones?.length ?? 0} cambios, con {escrituras(enGarmin)}. No se borra nada.
          </Dialog.Description>
          <ul className="mt-3 flex flex-col gap-1.5">
            {operaciones?.map((o) => (
              <li key={o.id} className="break-words">
                <b>{textoOperacion(o)}</b>: {o.titulo} ({fDiaLargo(o.fecha)})
              </li>
            ))}
          </ul>
          {bloqueos.length > 0 && (
            <ul className="text-warn mt-3">
              {bloqueos.map((b) => (
                <li key={b}>No se aplica: {b}</li>
              ))}
            </ul>
          )}
          <div className="mt-4 flex flex-wrap justify-end gap-2">
            <Button onClick={onCancel}>Volver sin escribir</Button>
            <Button variante="principal" disabled={!operaciones?.length} onClick={onConfirm}>
              Confirmar ({escrituras(enGarmin)})
            </Button>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export function SincronizarPlanGarmin({ selecciones, onHecho }: { selecciones: Seleccion[]; onHecho(): void }) {
  const recargar = useRecargaPlanGarmin();
  const [previstas, setPrevistas] = useState<Operacion[] | null>(null);
  const [bloqueos, setBloqueos] = useState<string[]>([]);
  const [resultados, setResultados] = useState<Operacion[]>([]);
  const [enviando, setEnviando] = useState(false);
  const [aviso, setAviso] = useState('');
  const enCurso = useRef(false);

  const revisar = async () => {
    setAviso('');
    setResultados([]);
    try {
      const r = await prepararSincronizacion(selecciones);
      const motivos = [...new Set(r.bloqueos.map((b) => b.motivo))];
      if (r.operaciones.length) {
        setBloqueos(motivos);
        setPrevistas(r.operaciones);
        return;
      }
      setAviso(motivos.length ? motivos.join(' ') : 'Decisión guardada: no hay nada que escribir.');
      onHecho();
      await recargar();
    } catch (e) {
      setAviso(comoApiError(e).message);
    }
  };

  const confirmar = async () => {
    if (enCurso.current || !previstas) return; // un doble clic no envía dos veces
    enCurso.current = true;
    const lista = previstas;
    setPrevistas(null);
    setEnviando(true);
    try {
      const r = await confirmarSincronizacion(
        lista.map((o) => o.id),
        lista.filter((o) => o.direccion === 'a_garmin').length,
      );
      setResultados(r.operaciones);
      onHecho();
    } catch (e) {
      // Sin respuesta no se sabe qué pasó: se mira en el historial, no se vuelve a enviar
      setAviso(`${comoApiError(e).message} Mira el historial antes de repetir.`);
    } finally {
      await recargar();
      enCurso.current = false;
      setEnviando(false);
    }
  };

  return (
    <div className="mt-3">
      <div className="flex flex-wrap items-center gap-2">
        <p>{selecciones.length === 1 ? '1 cambio elegido' : `${selecciones.length} cambios elegidos`}</p>
        <Button variante="principal" disabled={!selecciones.length || enviando} onClick={() => void revisar()}>
          Revisar y confirmar
        </Button>
      </div>
      {aviso && (
        <p role="status" className="mt-2">
          {aviso}
        </p>
      )}
      <EstadoSincronizacion enviando={enviando} resultados={resultados} />
      <DialogoConfirmacion
        operaciones={previstas}
        bloqueos={bloqueos}
        onConfirm={() => void confirmar()}
        onCancel={() => setPrevistas(null)}
      />
    </div>
  );
}
