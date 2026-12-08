import type { Esquemas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { hoyIso } from '@/utils/dates';
import { fD, fN, fR } from '@/utils/format';

const VACIA = <p className="text-suave">Todavía no hay datos de Garmin. Aparecerán tras sincronizar.</p>;
const FONDO = { ok: 'bg-ok', warn: 'bg-warn', bad: 'bg-bad', neutral: 'bg-neutral' } as const;
const TEXTO = { ok: 'text-ok', warn: 'text-warn', bad: 'text-bad', neutral: 'text-suave' } as const;

function Dia({ fecha }: { fecha: string | null }) {
  if (!fecha) return null;
  if (fecha === hoyIso()) return <p className="text-suave text-xs">Dato de hoy</p>;
  return <p className="text-warn text-xs">Dato del {fD(fecha)}: no es de hoy</p>;
}

function Zapatillas({ z }: { z: Esquemas['Zapatillas'] | null }) {
  if (!z) return VACIA;
  return (
    <>
      {z.pares.map((p) => (
        <div key={p.nombre} className="mb-2.5">
          <b>{p.nombre}</b>
          <p className="text-2xl font-bold">
            {fN(p.km)} <span className="text-suave text-sm">km{p.limite_km ? ` de ${fR(p.limite_km)}` : ''}</span>
          </p>
          {p.pct != null && (
            <progress className="w-full" max={100} value={p.pct} aria-label={`${fR(p.pct)} % del límite`} />
          )}
          {p.actividades != null && <p className="text-suave text-xs">{fR(p.actividades)} actividades</p>}
          {p.aviso && <p className={`text-xs font-semibold ${TEXTO[p.estado]}`}>{p.aviso}</p>}
        </div>
      ))}
      <Dia fecha={z.fecha} />
    </>
  );
}

function Equilibrio({ q }: { q: Esquemas['Equilibrio'] | null }) {
  if (!q) return VACIA;
  return (
    <>
      {q.titulo && <p className="text-lg font-bold">{q.titulo}</p>}
      <Dia fecha={q.fecha} />
      {q.filas.map((f) => (
        <div key={f.nombre} className="mt-2.5">
          <div className="flex justify-between gap-2">
            <b>{f.nombre}</b>
            <span>{fR(f.valor)}</span>
          </div>
          <div className="bg-borde relative my-1 h-2.5 overflow-hidden rounded" aria-hidden="true">
            <i className={`absolute inset-y-0 left-0 ${FONDO[f.estado]}`} style={{ width: `${f.pct}%` }} />
            <i
              className="border-texto absolute inset-y-0 rounded-sm border-2 opacity-60"
              style={{ left: `${f.desde}%`, width: `${f.ancho}%` }}
            />
          </div>
          <p className="text-suave text-xs">
            {f.situacion
              ? `${f.situacion.charAt(0).toUpperCase()}${f.situacion.slice(1)} · objetivo ${fR(f.min)}–${fR(f.max)}`
              : 'Sin objetivo'}
          </p>
        </div>
      ))}
    </>
  );
}

export function TarjetasGarmin({ forma }: { forma: Esquemas['FormaVista'] }) {
  const e = forma.estado;
  return (
    <Grid>
      <Card title="Zapatillas" className="md:col-span-4">
        <Zapatillas z={forma.zapatillas} />
      </Card>
      <Card title="Estado de entrenamiento" className="md:col-span-4">
        {e ? (
          <>
            <p className="text-2xl font-bold">{e.titulo}</p>
            <Dia fecha={e.fecha} />
            <div className="mt-2">
              <Metrics>
                {e.filas.map(([valor, texto]) => (
                  <Metric key={texto} valor={valor} texto={texto} />
                ))}
              </Metrics>
            </div>
            <p className="text-suave mt-1.5 text-xs">Valoración de Garmin; puede no coincidir con la del Resumen.</p>
          </>
        ) : (
          VACIA
        )}
      </Card>
      <Card title="Equilibrio de carga · 4 semanas" className="md:col-span-4">
        <Equilibrio q={forma.equilibrio} />
      </Card>
    </Grid>
  );
}
