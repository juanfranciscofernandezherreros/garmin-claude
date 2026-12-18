// Volumen semanal, reparto por tipo y calendario de actividad, con las cifras ya agregadas por el backend.
import { useState } from 'react';
import type { Esquemas, ConActividad } from '@/api/types';
import { CategoryChart } from '@/components/charts/CategoryChart';
import { Card } from '@/components/common/Card';
import { EmptyState } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { diaMes, sumarDias } from '@/utils/dates';
import { fD, fN } from '@/utils/format';
import { nombreTipo } from './hooks/filtros';

const METRICAS = [
  ['km', 'km', (n: number) => `${fN(n)} km`],
  ['h', 'horas', (n: number) => `${fN(n)} h`],
  ['n', 'sesiones', (n: number) => String(Math.round(n))],
] as const;

function Volumen({ semanas }: { semanas: Esquemas['VolumenSemanas'] }) {
  const [metrica, setMetrica] = useState<(typeof METRICAS)[number]>(METRICAS[0]);
  return (
    <Card
      title="Volumen semanal"
      className="md:col-span-8"
      aside={
        <span className="flex gap-1">
          {METRICAS.map((m) => (
            <Button
              key={m[0]}
              aria-pressed={m === metrica}
              variante={m === metrica ? 'principal' : 'secundario'}
              onClick={() => setMetrica(m)}
            >
              {m[1]}
            </Button>
          ))}
        </span>
      }
    >
      <CategoryChart
        titulo={`Volumen semanal en ${metrica[1]}`}
        formato={metrica[2]}
        barras={semanas[metrica[0]].map((s) => ({
          etiqueta: diaMes(s.lunes),
          valor: s.valor,
          detalle: `Semana del ${fD(s.lunes)}`,
        }))}
      />
    </Card>
  );
}

function PorTipo({ v, filas }: { v: ConActividad; filas: Esquemas['PorTipo'][] }) {
  return (
    <Card title="Por tipo (tiempo)" className="md:col-span-4">
      {filas.length ? (
        filas.map((f) => {
          const t = nombreTipo(v, f.tipo);
          return (
            <div key={f.tipo} className="my-2">
              <div className="flex justify-between gap-2">
                <span>
                  {t.icono} {t.nombre}
                </span>
                <span className="text-suave">
                  {fN(f.seg / 3600)} h · {Math.round(f.pct)}%
                </span>
              </div>
              <div className="bg-borde mt-1 h-2 rounded" aria-hidden="true">
                <div className="h-2 rounded" style={{ width: `${f.pct}%`, background: t.color }} />
              </div>
            </div>
          );
        })
      ) : (
        <EmptyState>Sin datos</EmptyState>
      )}
    </Card>
  );
}

/** Una columna por semana y una casilla por día; la intensidad es la que manda el backend. */
function Calor({ v, calendario }: { v: ConActividad; calendario: Esquemas['CalendarioActividad'] }) {
  const { abrirActividad } = useFicha();
  const porFecha = new Map(calendario.dias.map((d) => [d.fecha, d]));
  const dias: string[] = [];
  for (let k = calendario.desde; k <= calendario.hasta; k = sumarDias(k, 1)) dias.push(k);
  const abrir = (fecha: string) => {
    const a = v.actividad.lista.find((x) => x.inicio.startsWith(fecha));
    if (a) abrirActividad(a.id);
  };
  return (
    <Card title="Calendario de actividad" className="md:col-span-12">
      <div className="overflow-x-auto" tabIndex={0} role="region" aria-label="Calendario de actividad">
        <div className="grid w-max grid-flow-col grid-rows-7 gap-0.5">
          {dias.map((k) => {
            const d = porFecha.get(k);
            const texto = `${fD(k)}: ${d?.min ? `${Math.round(d.min)} min de actividad` : 'Descanso'}`;
            return d?.min ? (
              <button
                key={k}
                type="button"
                title={texto}
                aria-label={texto}
                onClick={() => abrir(k)}
                className="bg-acento size-3.5 rounded-sm"
                style={{ opacity: d.opacidad }}
              />
            ) : (
              <span key={k} title={texto} className="bg-borde size-3.5 rounded-sm opacity-50" />
            );
          })}
        </div>
      </div>
    </Card>
  );
}

export function ActivityCharts({ v, combo }: { v: ConActividad; combo: Esquemas['Combo'] }) {
  return (
    <>
      <Volumen semanas={combo.semanas} />
      <PorTipo v={v} filas={combo.porTipo} />
      <Calor v={v} calendario={combo.calendario} />
    </>
  );
}
