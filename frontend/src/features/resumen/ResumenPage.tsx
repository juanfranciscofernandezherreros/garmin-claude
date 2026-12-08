import type { Esquemas, Vistas } from '@/api/types';
import { CategoryChart } from '@/components/charts/CategoryChart';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { UmbralLactato } from '@/features/forma/UmbralLactato';
import { diaMes } from '@/utils/dates';
import { fD, fR } from '@/utils/format';

const COLOR_BARRA = { curso: '#cbd5e1', real: 'var(--ac)', plan: '#94a3b8' } as const;
const km = (v: number) => `${Math.round(v)} km`;

function Puntos({ puntos, vacio }: { puntos: Esquemas['Punto'][]; vacio: string }) {
  if (!puntos.length) return <p className="text-suave">{vacio}</p>;
  return (
    <ul className="grid gap-3">
      {puntos.map((p) => (
        <li key={p.titulo} className="flex gap-3">
          <span aria-hidden="true">{p.icono}</span>
          <span>
            <b className="block">{p.titulo}</b>
            <span className="text-suave">{p.texto}</span>
          </span>
        </li>
      ))}
    </ul>
  );
}

function Frases({ lista }: { lista: string[] }) {
  return (
    <ul className="list-disc pl-5">
      {lista.map((f) => (
        <li key={f}>{f}</li>
      ))}
    </ul>
  );
}

function Resumen({ v }: { v: Vistas }) {
  const r = v.resumen;
  if (!r) return <EmptyState>No hay resumen disponible.</EmptyState>;
  return (
    <>
      <Grid>
        <Card
          title={`Tu entrenador · análisis del ${r.fecha ? fD(r.fecha) : '–'}`}
          className="border-l-4 md:col-span-12"
          style={{ borderLeftColor: r.color }}
        >
          <p className="mb-2 flex items-center gap-2">
            <span className="size-3 shrink-0 rounded-full" style={{ background: r.color }} aria-hidden="true" />
            <b className="text-lg">{r.titulo}</b>
          </p>
          <Frases lista={r.frases.slice(0, 3)} />
          {r.frases.length > 3 && (
            <details className="mt-1">
              <summary className="text-acento">Ver análisis completo</summary>
              <Frases lista={r.frases.slice(3)} />
            </details>
          )}
        </Card>
        <Card title="Números clave" className="md:col-span-12">
          <Metrics>
            {r.kpi.map((k) => (
              <Metric key={k.texto} valor={k.valor} texto={k.texto} />
            ))}
          </Metrics>
        </Card>
        <Card title="Prioridades de esta semana" className="md:col-span-7">
          <Puntos puntos={r.prioridades} vacio="Sin plan para esta semana." />
        </Card>
        <Card title="Volumen semanal · real vs plan" className="md:col-span-5">
          <CategoryChart
            titulo="Volumen semanal real y del plan"
            formato={km}
            barras={r.volumen.map((b) => ({
              etiqueta: diaMes(b.lunes),
              valor: b.valor,
              color: COLOR_BARRA[b.tipo],
              detalle: `Semana del ${fD(b.lunes)}${b.real != null ? ` · hecho ${fR(b.real)} km` : ''}${b.plan != null ? ` · plan ${fR(b.plan)} km` : ''}`,
            }))}
          />
          <p className="text-suave mt-1 text-xs">Azul: real · gris: plan · gris claro: semana en curso (plan)</p>
        </Card>
        <Card title="Lo que va bien" className="md:col-span-6">
          <Puntos puntos={r.bien} vacio="Aún no hay suficientes datos." />
        </Card>
        <Card title="A vigilar" className="md:col-span-6">
          <Puntos puntos={r.vigilar} vacio="Nada importante que corregir. ¡Sigue así!" />
        </Card>
        {r.notas.length > 0 && (
          <Card title="Notas" className="md:col-span-12">
            <Puntos puntos={r.notas} vacio="" />
          </Card>
        )}
      </Grid>
      {v.forma.umbral && <UmbralLactato u={v.forma.umbral} />}
      <p className="text-suave mt-3 text-xs">
        Orientación automática a partir de tus datos de Garmin y del plan. No sustituye a un entrenador ni a un médico.
      </p>
    </>
  );
}

export function ResumenPage() {
  return <ConVistas>{(v) => <Resumen v={v} />}</ConVistas>;
}
