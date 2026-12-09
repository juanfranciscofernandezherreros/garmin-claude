// Mi agenda de comidas: lo apuntado cada día, con el borrador a salvo si falla el guardado o se cambia de pestaña.
import { useState } from 'react';
import { useApuntes } from '@/api/mutations';
import { claves } from '@/api/queryKeys';
import type { Vistas } from '@/api/types';
import { ConfirmDialog } from '@/components/common/ConfirmDialog';
import { Input } from '@/components/common/Field';
import { EmptyState, ErrorState, LoadingSkeleton } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { diaMes, hoyIso, sumarDias } from '@/utils/dates';
import { fDiaLargo } from '@/utils/format';
import { comidasDelDia, diasConComidas, momentoPropuesto, nombreMomento } from './comidas';
import { MealForm, type Borrador } from './MealForm';

const AVISO_SNAPSHOT =
  'La agenda de comidas se escribe y se lee en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, no puede guardar.';

/** Borradores por día, solo en memoria. */
const borradores = new Map<string, Borrador>();

function Agenda({ v }: { v: Vistas }) {
  const fuente = useFuente();
  const { lista, crear, editar, borrar, fallo, limpiar } = useApuntes(claves.comidas, fuente.comidas);
  const hoy = hoyIso();
  const [dia, setDia] = useState(hoy);
  const [borrador, setBorrador] = useState<Borrador | null>(() => borradores.get(hoy) ?? null);
  const [edicion, setEdicion] = useState<(Borrador & { id: number }) | null>(null);
  const [porBorrar, setPorBorrar] = useState<number | null>(null);

  if (lista.isPending) return <LoadingSkeleton />;
  if (lista.isError && !lista.data) return <ErrorState error={lista.error} onRetry={() => void lista.refetch()} />;
  const todas = lista.data ?? [];
  const delDia = comidasDelDia(todas, dia);
  const nuevo = borrador ?? { momento: momentoPropuesto(new Date().getHours(), delDia), texto: '' };
  const recomendado = v.calendarioComidas?.dias[dia]?.comida;
  const anteriores = diasConComidas(todas, 14);

  const ver = (k: string) => {
    if (!k || k > hoy) return;
    limpiar();
    setDia(k);
    setBorrador(borradores.get(k) ?? null);
    setEdicion(null);
  };
  const escribir = (b: Borrador) => {
    borradores.set(dia, b);
    setBorrador(b);
  };
  const anadir = () => {
    limpiar();
    const k = dia;
    crear.mutate(
      { fecha: k, momento: nuevo.momento, texto: nuevo.texto.trim() },
      {
        onSuccess: () => {
          borradores.delete(k);
          setBorrador(null);
        },
      },
    );
  };

  return (
    <>
      <div className="flex flex-wrap items-center gap-2">
        <Button aria-label="Día anterior" onClick={() => ver(sumarDias(dia, -1))}>
          ←
        </Button>
        <Input type="date" value={dia} max={hoy} aria-label="Día" onChange={(e) => ver(e.target.value)} />
        <Button aria-label="Día siguiente" disabled={dia >= hoy} onClick={() => ver(sumarDias(dia, 1))}>
          →
        </Button>
        {dia !== hoy && <Button onClick={() => ver(hoy)}>Hoy</Button>}
      </div>
      <p className="mt-2.5">
        <b>{fDiaLargo(dia)}</b>
        {dia === hoy && <span className="text-suave"> · hoy</span>}
        {recomendado && (
          <span className="text-suave">
            {' '}
            · el plan recomienda un día{' '}
            <b className="text-texto border-b-2" style={{ borderColor: recomendado.col }}>
              {recomendado.tipo.toLowerCase().replace(/^día /, '')}
            </b>
            {recomendado.kp[0] && ` (${recomendado.kp[0][0]})`}
          </span>
        )}
      </p>
      {delDia.length === 0 && <EmptyState>Sin apuntes este día.</EmptyState>}
      <ul>
        {delDia.map((c) =>
          edicion?.id === c.id ? (
            <li key={c.id} className="border-borde mt-2 border-t pt-2">
              <MealForm
                valor={edicion}
                onChange={(b) => setEdicion({ ...b, id: c.id })}
                onCancel={() => setEdicion(null)}
                enviando={editar.isPending}
                boton="Guardar"
                onSubmit={() => {
                  limpiar();
                  editar.mutate(
                    { id: c.id, datos: { momento: edicion.momento, texto: edicion.texto.trim() } },
                    { onSuccess: () => setEdicion(null) },
                  );
                }}
              />
            </li>
          ) : (
            <li key={c.id} className="border-borde mt-2 flex flex-wrap items-start gap-2 border-t pt-2">
              <b className="min-w-28">{nombreMomento(c.momento)}</b>
              <span className="min-w-0 flex-1 break-words whitespace-pre-wrap">{c.texto}</span>
              <span className="flex gap-1">
                <Button onClick={() => setEdicion({ id: c.id, momento: c.momento, texto: c.texto })}>Editar</Button>
                <Button onClick={() => setPorBorrar(c.id)}>Borrar</Button>
              </span>
            </li>
          ),
        )}
      </ul>
      <MealForm valor={nuevo} onChange={escribir} onSubmit={anadir} enviando={crear.isPending} boton="Añadir" />
      {fallo && (
        <p role="alert" className="text-warn mt-2">
          No se ha guardado. {fallo.message}
        </p>
      )}
      {anteriores.length > 0 && (
        <>
          <p className="text-suave mt-3.5">Últimos días con apuntes</p>
          <div className="flex flex-wrap gap-1.5">
            {anteriores.map((d) => (
              <Button
                key={d.fecha}
                variante={d.fecha === dia ? 'principal' : 'secundario'}
                aria-pressed={d.fecha === dia}
                onClick={() => ver(d.fecha)}
              >
                {diaMes(d.fecha)} · {d.apuntes}
              </Button>
            ))}
          </div>
        </>
      )}
      <ConfirmDialog
        abierto={porBorrar !== null}
        titulo="¿Borrar este apunte?"
        descripcion="No se puede deshacer."
        onCancel={() => setPorBorrar(null)}
        onConfirm={() => {
          if (porBorrar !== null) {
            limpiar();
            borrar.mutate(porBorrar);
          }
          setPorBorrar(null);
        }}
      />
    </>
  );
}

export function MealCalendar({ v }: { v: Vistas }) {
  const fuente = useFuente();
  if (fuente.modo === 'snapshot') {
    return (
      <>
        <p className="font-semibold">Requiere conexión</p>
        <p className="text-suave">{AVISO_SNAPSHOT}</p>
      </>
    );
  }
  return <Agenda v={v} />;
}
