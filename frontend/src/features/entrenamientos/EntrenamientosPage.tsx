// Entrenamientos (spec 0098): cargar el PDF del mes, ver todas sus sesiones y elegir una para revisarla.
import { useState, type FormEvent } from 'react';
import { comoApiError } from '@/api/errors';
import { Card, Grid } from '@/components/common/Card';
import { Input, Select } from '@/components/common/Field';
import { EmptyState } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { fDiaLargo } from '@/utils/format';
import { interpretarPdf, MAXIMO_PDF_BYTES, type Importacion, type Resultado, type Sesion } from './api';
import { textoPaso } from './pasos';
import { Pendientes } from './Pendientes';
import { RevisionSesion } from './RevisionSesion';

const ESTADO = {
  en_progreso: 'En curso',
  programado: 'Ya creada y programada',
  creado_sin_programar: 'Creada, sin programar',
  resultado_desconocido: 'Resultado desconocido: míralo en Garmin Connect',
  fallido: 'No se pudo crear',
} as const;

function Fila({ sesion, resultado, onElegir }: { sesion: Sesion; resultado?: Resultado; onElegir(): void }) {
  const fecha = sesion.fecha ? fDiaLargo(sesion.fecha) : 'Sin fecha';
  return (
    <li
      className={`bg-tarjeta border-borde rounded-xl border p-3 ${sesion.destacada ? 'border-l-acento border-l-4' : ''}`}
    >
      <article aria-label={`${fecha}: ${sesion.nombre}`} className="flex flex-col items-start gap-1">
        <p className="text-suave text-sm">
          {fecha}
          {sesion.destacada && <strong className="text-texto ml-2">Series del miércoles</strong>}
        </p>
        <h3 className="font-semibold break-words">{sesion.nombre}</h3>
        {sesion.pasos.length > 0 && (
          <ol className="list-decimal pl-5 break-words">
            {sesion.pasos.map((p, i) => (
              <li key={i}>{textoPaso(p)}</li>
            ))}
          </ol>
        )}
        {sesion.avisos.map((a) => (
          <p key={a} className="text-warn text-sm">
            {a}
          </p>
        ))}
        {resultado && (
          <p className="text-sm font-medium">
            {resultado.duplicada
              ? resultado.estado === 'en_progreso'
                ? 'Repetida: ábrela para ver cómo va'
                : 'Ya está publicada o en camino'
              : resultado.incierta && resultado.estado === 'creado_sin_programar'
                ? 'Creada, sin confirmar si está programada'
                : ESTADO[resultado.estado]}
          </p>
        )}
        {sesion.compatible ? (
          <Button onClick={onElegir} aria-label={`Revisar ${sesion.nombre}, ${fecha}`}>
            {sesion.publicable ? 'Revisar y crear' : 'Revisar y corregir'}
          </Button>
        ) : (
          <p className="text-suave text-sm font-medium">No se puede crear en Garmin</p>
        )}
      </article>
    </li>
  );
}

export function EntrenamientosPage() {
  const [fichero, setFichero] = useState<File | null>(null);
  const [leyendo, setLeyendo] = useState(false);
  const [fallo, setFallo] = useState('');
  const [importacion, setImportacion] = useState<Importacion | null>(null);
  const [soloSeries, setSoloSeries] = useState(false);
  const [elegida, setElegida] = useState<string | null>(null);
  const [resultados, setResultados] = useState<Record<string, Resultado>>({});

  const leer = async (e: FormEvent) => {
    e.preventDefault();
    if (!fichero) return setFallo('Elige el PDF del mes.');
    if (!/\.pdf$/i.test(fichero.name)) return setFallo('El fichero tiene que ser un PDF.');
    if (fichero.size > MAXIMO_PDF_BYTES) return setFallo('El PDF supera los 10 MB.');
    setFallo('');
    setLeyendo(true);
    setImportacion(null);
    setResultados({});
    try {
      setImportacion(await interpretarPdf(fichero));
    } catch (error) {
      setFallo(comoApiError(error).message);
    } finally {
      setLeyendo(false);
    }
  };

  const sesion = importacion?.sesiones.find((s) => s.id === elegida);
  if (importacion && sesion) {
    return (
      <RevisionSesion
        key={sesion.id}
        importacionId={importacion.importacionId}
        sesion={sesion}
        resultado={resultados[sesion.id]}
        onResultado={(r) => setResultados((previos) => ({ ...previos, [sesion.id]: r }))}
        onVolver={() => setElegida(null)}
      />
    );
  }

  const visibles = importacion?.sesiones.filter((s) => !soloSeries || s.destacada) ?? [];
  return (
    <Grid>
      <Pendientes />
      <Card title="Cargar el PDF del mes" className="md:col-span-12">
        <p className="text-suave mb-3">
          Se lee en este ordenador y no se guarda. Cargarlo no crea nada en Garmin. Máximo 10 MB.
        </p>
        <form onSubmit={(e) => void leer(e)} className="flex flex-wrap items-center gap-2" noValidate>
          <Input
            type="file"
            accept="application/pdf,.pdf"
            aria-label="PDF del mes"
            className="max-w-full"
            disabled={leyendo}
            onChange={(e) => setFichero(e.target.files?.[0] ?? null)}
          />
          <Button type="submit" variante="principal" disabled={leyendo}>
            Leer PDF
          </Button>
        </form>
        {leyendo && (
          <p role="status" className="mt-3 animate-pulse">
            Leyendo el PDF con la IA de este ordenador. Puede tardar varios minutos.
          </p>
        )}
        {fallo && (
          <p role="alert" className="text-warn mt-3">
            {fallo}
          </p>
        )}
      </Card>
      {importacion && (
        <section aria-labelledby="titulo-sesiones" className="min-w-0 md:col-span-12">
          <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
            <h2 id="titulo-sesiones" className="font-semibold">
              Sesiones del PDF ({visibles.length} de {importacion.sesiones.length})
            </h2>
            <Select
              aria-label="Filtrar sesiones"
              value={soloSeries ? 'series' : 'todas'}
              onChange={(e) => setSoloSeries(e.target.value === 'series')}
            >
              <option value="todas">Todas</option>
              <option value="series">Series del miércoles</option>
            </Select>
          </div>
          {visibles.length === 0 ? (
            <EmptyState>No hay series de miércoles en este PDF.</EmptyState>
          ) : (
            <ul className="flex flex-col gap-3">
              {visibles.map((s) => (
                <Fila key={s.id} sesion={s} resultado={resultados[s.id]} onElegir={() => setElegida(s.id)} />
              ))}
            </ul>
          )}
        </section>
      )}
    </Grid>
  );
}
