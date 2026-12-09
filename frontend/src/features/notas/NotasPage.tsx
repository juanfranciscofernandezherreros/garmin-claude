import { useState } from 'react';
import { useApuntes } from '@/api/mutations';
import { claves } from '@/api/queryKeys';
import type { Nota } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { ConfirmDialog } from '@/components/common/ConfirmDialog';
import { Textarea } from '@/components/common/Field';
import { EmptyState, ErrorState, LoadingSkeleton } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { hoyIso } from '@/utils/dates';
import { fDiaLargo } from '@/utils/format';
import { agruparNotas } from './agrupar';
import { NoteForm } from './NoteForm';

const AVISO_SNAPSHOT =
  'Las notas se escriben y se leen en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, esta pestaña no puede guardarlas.';

function Fila({ nota, onSave, onDelete }: { nota: Nota; onSave(texto: string): Promise<unknown>; onDelete(): void }) {
  const [borrador, setBorrador] = useState<string | null>(null);
  const [guardando, setGuardando] = useState(false);
  if (borrador === null) {
    return (
      <li className="border-borde mt-2 flex flex-wrap items-start justify-between gap-2 border-t pt-2">
        <span className="min-w-0 flex-1 break-words whitespace-pre-wrap">{nota.texto}</span>
        <span className="flex gap-1">
          <Button onClick={() => setBorrador(nota.texto)}>Editar</Button>
          <Button onClick={onDelete}>Borrar</Button>
        </span>
      </li>
    );
  }
  const guardar = () => {
    setGuardando(true);
    onSave(borrador.trim()).then(
      () => {
        setGuardando(false);
        setBorrador(null);
      },
      () => setGuardando(false),
    );
  };
  return (
    <li className="border-borde mt-2 border-t pt-2">
      <Textarea
        value={borrador}
        onChange={(e) => setBorrador(e.target.value)}
        maxLength={2000}
        rows={3}
        aria-label="Texto de la nota"
        autoFocus
      />
      <span className="flex gap-1">
        <Button variante="principal" disabled={guardando || !borrador.trim()} onClick={guardar}>
          Guardar
        </Button>
        <Button onClick={() => setBorrador(null)}>Cancelar</Button>
      </span>
    </li>
  );
}

function Notas() {
  const fuente = useFuente();
  const { lista, crear, editar, borrar, fallo, limpiar } = useApuntes(claves.notas, fuente.notas);
  const [porBorrar, setPorBorrar] = useState<number | null>(null);
  const hoy = hoyIso();

  if (lista.isPending) return <LoadingSkeleton />;
  if (lista.isError && !lista.data) return <ErrorState error={lista.error} onRetry={() => void lista.refetch()} />;
  const dias = agruparNotas(lista.data ?? [], hoy);

  return (
    <Grid>
      <Card title="Nueva nota" className="md:col-span-12">
        <NoteForm
          fechaInicial={hoy}
          enviando={crear.isPending}
          onSubmit={(n) => {
            limpiar();
            return crear.mutateAsync(n);
          }}
        />
        {fallo && (
          <p role="alert" className="text-warn mt-2">
            No se ha guardado. {fallo.message}
          </p>
        )}
      </Card>
      {dias.length === 0 && (
        <Card className="md:col-span-12">
          <EmptyState>Todavía no hay notas.</EmptyState>
        </Card>
      )}
      {dias.map((d) => (
        <Card
          key={d.fecha}
          className={`border-l-4 md:col-span-12 ${d.hoy ? 'border-l-acento' : d.futuro ? 'border-l-neutral' : ''}`}
        >
          <h2 className="font-semibold">
            {fDiaLargo(d.fecha)}
            {d.hoy && <span className="text-suave font-normal"> · hoy</span>}
          </h2>
          <ul>
            {d.notas.map((n) => (
              <Fila
                key={n.id}
                nota={n}
                onSave={(texto) => {
                  limpiar();
                  return editar.mutateAsync({ id: n.id, datos: { texto } });
                }}
                onDelete={() => setPorBorrar(n.id)}
              />
            ))}
          </ul>
        </Card>
      ))}
      <ConfirmDialog
        abierto={porBorrar !== null}
        titulo="¿Borrar esta nota?"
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
    </Grid>
  );
}

export function NotasPage() {
  const fuente = useFuente();
  if (fuente.modo === 'snapshot') {
    return (
      <Grid>
        <Card title="Tus notas" className="md:col-span-12">
          <p className="font-semibold">Requiere conexión</p>
          <p className="text-suave">{AVISO_SNAPSHOT}</p>
        </Card>
      </Grid>
    );
  }
  return <Notas />;
}
