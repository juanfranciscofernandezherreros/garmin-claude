import { useState } from 'react';
import type { Esquemas, Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { ConVistas } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { esFuerza } from '@/features/plan/dia';
import { hoyIso } from '@/utils/dates';
import { fR } from '@/utils/format';

const PASO = 30;

/** Las sesiones publicadas de un día (spec 0099), cada una con su ficha. */
function Publicadas({ fecha, lista }: { fecha: string; lista: Esquemas['PublicadaDia'][] }) {
  const { abrirEntrada } = useFicha();
  return lista.map((s) => (
    <button
      key={s.id}
      type="button"
      className="text-suave my-0.5 block min-h-6 text-left underline"
      onClick={() => abrirEntrada(fecha, s.id)}
    >
      {esFuerza(s) ? '🏋️' : '📋'} {s.titulo}
      {s.programada ? '' : s.incierta ? ' (sin confirmar)' : ' (sin programar)'}
    </button>
  ));
}

function Proximos({ futuros }: { futuros: Esquemas['Futuro'][] }) {
  const { abrirSesion } = useFicha();
  if (!futuros.length) return null;
  return (
    <Card title="Próximos días" className="mt-2">
      <ul>
        {futuros.map((f) => (
          <li key={f.fecha}>
            <button type="button" className="flex w-full gap-3 py-1 text-left" onClick={() => abrirSesion(f.fecha)}>
              <b className="min-w-16">{f.dl}</b>
              <span>
                {f.label && `${f.icono} ${f.label}`}
                {f.km ? ` · ${fR(f.km)} km` : ''}
              </span>
            </button>
            <Publicadas fecha={f.fecha} lista={f.publicadas} />
          </li>
        ))}
      </ul>
    </Card>
  );
}

function Dia({ d, hoy }: { d: Esquemas['DiaAgenda']; hoy: string }) {
  const { abrirSesion, abrirActividad } = useFicha();
  const plan = d.plan ? `${d.plan.icono} Plan: ${d.plan.label}${d.plan.km ? ` · ${fR(d.plan.km)} km` : ''}` : null;
  return (
    <Card className="mt-2 border-l-4" style={{ borderLeftColor: d.c }}>
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0">
          <h2 className="inline font-semibold">{d.dl}</h2>
          {d.fecha === hoy && <span className="bg-acento text-sobre-acento ml-2 rounded-full px-2 text-xs">Hoy</span>}
          {plan ? (
            <button
              type="button"
              className="text-suave my-0.5 block min-h-6 text-left underline"
              onClick={() => abrirSesion(d.fecha)}
            >
              {plan}
            </button>
          ) : (
            !d.publicadas.length && <p className="text-suave">Fuera del plan</p>
          )}
          <Publicadas fecha={d.fecha} lista={d.publicadas} />
        </div>
        <span className="rounded-full border px-2 py-0.5 text-xs font-semibold" style={{ borderColor: d.c }}>
          {d.v}
        </span>
      </div>
      {d.acts.map((a) => (
        <button
          key={a.id}
          type="button"
          className="text-acento my-0.5 block min-h-6 text-left"
          onClick={() => abrirActividad(a.id)}
        >
          {a.texto} →
        </button>
      ))}
      {d.salud.length > 0 && (
        <p className="text-suave flex flex-wrap gap-x-3 text-xs">
          {d.salud.map(([antes, valor, despues], i) => (
            <span key={i}>
              {antes}
              <b className="text-texto">{valor}</b>
              {despues}
            </span>
          ))}
        </p>
      )}
      {d.txt && <p className="mt-1">{d.txt}</p>}
    </Card>
  );
}

function Agenda({ v }: { v: Vistas }) {
  const [cuantos, setCuantos] = useState(PASO);
  const g = v.agendaDias;
  const hoy = hoyIso();
  // Semanas plegables: la actual y la anterior abiertas
  const semanas: { lunes: string; dias: Esquemas['DiaAgenda'][] }[] = [];
  for (const d of g.dias.slice(0, cuantos)) {
    const ultima = semanas.at(-1);
    if (ultima?.lunes === d.semana) ultima.dias.push(d);
    else semanas.push({ lunes: d.semana, dias: [d] });
  }
  if (!semanas.length) return <EmptyState>Todavía no hay días en la agenda.</EmptyState>;
  return (
    <>
      {semanas.map((s, i) => (
        <details key={s.lunes} open={i < 2} className="mt-3">
          <summary className="flex cursor-pointer flex-wrap justify-between gap-2 font-semibold">
            <span>{g.semanas[s.lunes]?.titulo}</span>
            <span>{g.semanas[s.lunes]?.km}</span>
          </summary>
          {s.dias.map((d) => (
            <div key={d.fecha}>
              <Dia d={d} hoy={hoy} />
              {d.fecha === hoy && <Proximos futuros={g.futuros} />}
            </div>
          ))}
        </details>
      ))}
      {g.dias.length > cuantos && (
        <div className="mt-4 text-center">
          <Button onClick={() => setCuantos((n) => n + PASO)}>Ver 30 días más</Button>
        </div>
      )}
    </>
  );
}

export function AgendaPage() {
  return <ConVistas>{(v) => <Agenda v={v} />}</ConVistas>;
}
