// El plan llega resuelto del backend: aquí no se calculan ni se reescriben sesiones.
import type { Vistas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { diasEntre, hoyIso } from '@/utils/dates';
import { fD, fR } from '@/utils/format';
import { Calendario } from './Calendario';
import { Cumplimiento } from './Cumplimiento';
import { SincronizarPlan } from './SincronizarPlan';

function Objetivo({ v }: { v: Vistas }) {
  const p = v.planPestana;
  const s = p.semanaActual;
  return (
    <Card title="Para qué es este plan" className="border-l-acento border-l-4 md:col-span-12">
      {/* El objetivo del plan trae negritas como «<b>…</b>»; el resto se pinta como texto. */}
      <p className="mb-3 text-base">{p.objetivo.split(/<\/?b>/).map((t, i) => (i % 2 ? <b key={i}>{t}</b> : t))}</p>
      <div className="grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-2">
        {p.fases.map((f, i) => (
          <div key={f.nombre} className="bg-fondo rounded-lg p-2.5">
            <p className="text-suave text-xs">
              Bloque {i + 1} · {f.fechas}
            </p>
            <b>{f.nombre}</b>
            <p className="text-suave text-xs">{f.texto}</p>
          </div>
        ))}
      </div>
      {s && (
        <>
          <p className="mt-3">
            Ahora estás en la <b>semana {s.n}</b>, fase <b>{s.fase}</b> (bloque {s.bloque}), con <b>{fR(s.km)} km</b> de
            carrera previstos:
          </p>
          <p className="text-suave">
            {s.dias.map((d) => `${d.d} ${d.label}${d.km ? ` (${fR(d.km)} km)` : ''}`).join(' · ')}
          </p>
        </>
      )}
      <p className="text-suave mt-1.5">{p.semanaTipo}</p>
    </Card>
  );
}

function Plan({ v }: { v: Vistas }) {
  const p = v.planPestana;
  const hoy = hoyIso();
  const media = p.media;
  const proximas = v.carreras.filter((c) => c.fecha >= hoy);
  return (
    <Grid>
      <SincronizarPlan />
      <Objetivo v={v} />
      {media && (
        <Card className="md:col-span-4">
          <Metric
            valor={`${Math.max(0, diasEntre(hoy, media.fecha))} días`}
            texto="para la Media Maratón de Madrid"
            nota={fD(media.fecha)}
          />
        </Card>
      )}
      <Card title="Próximas carreras" className="md:col-span-8">
        <Metrics>
          {proximas.map((c) => (
            <Metric
              key={`${c.fecha}-${c.nombre}`}
              valor={`${c.distancia ?? ''}${c.provisional ? ' (prov.)' : ''}`}
              texto={c.nombre}
              nota={`${fD(c.fecha)} · en ${diasEntre(hoy, c.fecha)} días`}
            />
          ))}
        </Metrics>
      </Card>
      <Cumplimiento filas={p.cumplimiento} />
      <Calendario v={v} />
      <Card title="Ritmos de referencia" className="md:col-span-12">
        {p.ritmosNota && <p className="text-suave mb-2">{p.ritmosNota}</p>}
        <Metrics>
          {p.ritmos.map((r) => (
            <Metric key={r.nombre} valor={r.ritmo} texto={r.nombre} />
          ))}
        </Metrics>
      </Card>
      <Card title="Claves del plan" className="md:col-span-12">
        <div className="grid grid-cols-[repeat(auto-fit,minmax(240px,1fr))] gap-2">
          {p.claves.map((c) => (
            <div key={c.titulo} className="bg-fondo rounded-lg p-2.5">
              <b>{c.titulo}</b>
              <p className="text-suave mt-1">{c.texto}</p>
            </div>
          ))}
        </div>
      </Card>
    </Grid>
  );
}

export function PlanPage() {
  return <ConVistas>{(v) => <Plan v={v} />}</ConVistas>;
}
