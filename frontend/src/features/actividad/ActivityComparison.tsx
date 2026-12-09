// La comparación la calcula FastAPI (métricas, colores, avisos, resumen y texto para copiar): aquí solo se pinta.
// Sin conexión no se pide ni se calcula nada.
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { claves } from '@/api/queryKeys';
import type { Comparacion, Esquemas, Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Drawer } from '@/components/common/Drawer';
import { Textarea } from '@/components/common/Field';
import { ErrorState, LoadingSkeleton } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { fD } from '@/utils/format';
import { nombreTipo } from './hooks/filtros';

/** La barra llega hasta ±50 %: el mismo tope con el que el backend recorta «barra». */
const TOPE_BARRA = 50;
const TONO = { ok: 'text-ok', bad: 'text-bad', neutral: '' } as const;
const RELLENO = { ok: 'bg-ok', bad: 'bg-bad', neutral: 'bg-neutral' } as const;

function Cabecera({ v, a, papel }: { v: Vistas; a: Esquemas['Actividad']; papel: string }) {
  const t = nombreTipo(v, a.type);
  return (
    <div className="bg-tarjeta border-borde min-w-0 rounded-xl border p-3">
      <p className="text-suave text-xs">{papel}</p>
      <b className="block break-words">
        {t.icono} {a.activityName || t.nombre}
      </b>
      <p className="text-suave text-xs">
        {fD(a.startTimeLocal)} · {a.startTimeLocal.slice(11, 16)}
      </p>
    </div>
  );
}

function lectura(f: Esquemas['FilaComparacion']) {
  if (f.color === 'ok') return 'mejora';
  if (f.color === 'bad') return 'empeora';
  return f.sentido === 'igual' ? 'igual' : '';
}

function Copiar({ texto }: { texto: string }) {
  const [estado, setEstado] = useState<'nada' | 'copiado' | 'a-mano'>('nada');
  const copiar = () => {
    if (!navigator.clipboard?.writeText) return setEstado('a-mano');
    navigator.clipboard.writeText(texto).then(
      () => setEstado('copiado'),
      () => setEstado('a-mano'),
    );
  };
  return (
    <div className="mt-2">
      <Button onClick={copiar}>Copiar para Claude</Button>
      <p aria-live="polite" className="text-suave text-xs">
        {estado === 'copiado' && 'Copiado. Pégalo en Claude si quieres que te lo explique.'}
        {estado === 'a-mano' && 'No se ha podido copiar solo. Selecciona el texto y cópialo:'}
      </p>
      {estado === 'a-mano' && (
        <Textarea
          readOnly
          rows={9}
          value={texto}
          aria-label="Texto para copiar"
          onFocus={(e) => e.target.select()}
          autoFocus
        />
      )}
    </div>
  );
}

function Resultado({ v, c }: { v: Vistas; c: Comparacion }) {
  if (!c.comparable || !c.ref || !c.nueva) {
    return (
      <p role="alert" className="text-warn">
        {c.motivo}
      </p>
    );
  }
  return (
    <>
      <p className="text-suave">
        {c.deporte} · {c.dias === 1 ? '1 día' : `${c.dias} días`} entre las dos · los porcentajes son respecto a la más
        antigua
      </p>
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        <Cabecera v={v} a={c.ref} papel="Referencia (la más antigua)" />
        <Cabecera v={v} a={c.nueva} papel="Más reciente" />
      </div>
      {c.avisos.map((a) => (
        <p key={a} role="note" className="text-warn mt-2">
          ⚠️ {a}
        </p>
      ))}
      <Card title="Diferencias" className="mt-3">
        <ul>
          {c.filas.map((f) => (
            <li key={f.clave} className="border-borde grid grid-cols-2 gap-x-3 py-2 not-first:border-t">
              <div>
                <b className="block">{f.etiqueta}</b>
                <span className="text-suave">
                  {f.texto.ref} → {f.texto.nueva}
                </span>
              </div>
              <div className={`text-right ${f.sinDatos ? '' : TONO[f.color]}`}>
                {f.sinDatos ? (
                  <b>Sin datos</b>
                ) : (
                  <>
                    <b className="block">{f.texto.dif || '0'}</b>
                    <span className="text-xs">
                      {f.texto.pct}
                      {lectura(f) && ` · ${lectura(f)}`}
                    </span>
                  </>
                )}
              </div>
              <div className="bg-borde relative col-span-2 mt-1 h-1.5 rounded" aria-hidden="true">
                {!f.sinDatos && !!f.barra && (
                  <i
                    className={`absolute inset-y-0 ${RELLENO[f.color]}`}
                    style={{
                      [f.barra < 0 ? 'right' : 'left']: '50%',
                      width: `${(Math.abs(f.barra) / TOPE_BARRA) * 50}%`,
                    }}
                  />
                )}
              </div>
            </li>
          ))}
        </ul>
        <p className="text-suave mt-2 text-xs">
          Verde: mejora; rojo: empeora. En gris, lo que no es mejor ni peor por sí mismo o no se puede interpretar (por
          ejemplo, con distancias o desniveles muy distintos). Las barras llegan hasta ±{TOPE_BARRA} %.
        </p>
      </Card>
      <Card title="Resumen" className="mt-3">
        {c.resumen.map((frase) => (
          <p key={frase} className="mb-1.5">
            {frase}
          </p>
        ))}
        <Copiar texto={c.texto} />
        <p className="text-suave mt-2 text-xs">
          El resumen se hace en este ordenador con las cifras de arriba; nada sale de él. «Copiar para Claude» copia
          esas cifras (sin nombre, fecha ni lugar) por si quieres pegarlas tú en Claude.
        </p>
      </Card>
    </>
  );
}

export function ActivityComparison({ v, a, b, onClose }: { v: Vistas; a: number; b: number; onClose(): void }) {
  const fuente = useFuente();
  const { data, error, refetch, isFetching } = useQuery({
    queryKey: claves.comparacion(a, b),
    queryFn: ({ signal }) => fuente.comparar(a, b, signal),
    enabled: fuente.modo === 'conectado',
  });
  return (
    <Drawer titulo="Comparar entrenamientos" onClose={onClose}>
      {fuente.modo !== 'conectado' ? (
        <p>Requiere conexión</p>
      ) : data ? (
        <Resultado v={v} c={data} />
      ) : error && !isFetching ? (
        <ErrorState error={error} onRetry={() => void refetch()} />
      ) : (
        <LoadingSkeleton />
      )}
    </Drawer>
  );
}
