import type { ReactNode } from 'react';
import type { Esquemas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { StatusDot } from '@/components/common/StatusIndicator';
import { fDia, fH, fR } from '@/utils/format';

type R = Esquemas['Recuperacion'];

function Comparado({ dif, unidad }: { dif: Esquemas['Diferencia'] | null; unidad: string }) {
  if (!dif) return null;
  if (!dif.d) return <small className="block">= media 7 días</small>;
  return (
    <small className={`block ${dif.bueno ? 'text-ok' : 'text-bad'}`}>
      {dif.d > 0 ? '+' : '−'}
      {fR(Math.abs(dif.d))}
      {unidad} vs media 7 días
    </small>
  );
}

export function Veredicto({ r }: { r: R }) {
  return (
    <Card title="Recuperación · ¿entreno como está previsto?" className="md:col-span-12">
      <div className="flex flex-wrap items-center gap-3">
        <StatusDot estado={r.estado} />
        <b className="text-lg">{r.titulo}</b>
        <span className="text-suave">{r.motivos.length ? `Motivo: ${r.motivos.join(' · ')}` : r.texto}</span>
      </div>
      {r.faltan && <p className="text-warn mt-1.5">{r.faltan}</p>}
    </Card>
  );
}

function Celda({
  titulo,
  valor,
  nota,
  children,
}: {
  titulo: string;
  valor: string;
  nota: string;
  children?: ReactNode;
}) {
  return (
    <div className="min-w-0">
      <span className="text-suave block text-xs">{titulo}</span>
      <b className="block text-xl">{valor}</b>
      <small className="text-suave">{nota}</small>
      {children}
    </div>
  );
}

export function ComoEstas({ r, alDia }: { r: R; alDia: boolean }) {
  const { sueno: s, vfc: v, pulso: p, bb: b } = r;
  const cuando = (fresca: boolean, fecha: string, hoy: string) => (alDia && fresca ? hoy : fDia(fecha));
  const maximo = alDia && b.fresca ? 'máx. de hoy' : 'máx. del día';
  return (
    <Card title="Cómo estás" className="md:col-span-12">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {s && (
          <Celda
            titulo={`Sueño · ${cuando(s.fresca, s.fecha, 'anoche')}`}
            valor={fH(s.h)}
            nota={`${s.pts != null ? `puntuación ${s.pts}/100 · ` : ''}profundo ${fH(s.profundo_h)} · REM ${fH(s.rem_h)}`}
          >
            <Comparado dif={s.dif} unidad=" h" />
          </Celda>
        )}
        {v && (
          <Celda
            titulo={`VFC nocturna · ${cuando(v.fresca, v.fecha, 'anoche')}`}
            valor={`${fR(v.ms)} ms`}
            nota={`${v.estado}${v.baja ? ` · tu rango ${v.baja}–${v.alta} ms` : ''}`}
          >
            {v.media7 != null && <small className="text-suave block">media 7 días: {fR(v.media7)} ms</small>}
          </Celda>
        )}
        {p && (
          <Celda
            titulo={`Pulso en reposo · ${cuando(p.fresca, p.fecha, 'hoy')}`}
            valor={`${fR(p.ppm)} ppm`}
            nota={p.media7 != null ? `media 7 días: ${Math.round(p.media7)} ppm` : ''}
          >
            <Comparado dif={p.dif} unidad=" ppm" />
          </Celda>
        )}
        <Celda
          titulo={`Body Battery · ${b.fecha ? cuando(b.fresca, b.fecha, 'hoy') : 'sin datos'}`}
          valor={fR(b.valor)}
          nota={`${b.despertar ? 'al despertar' : maximo} · mín. ${fR(b.min)}`}
        >
          {b.estresAyer != null && <small className="text-suave block">estrés medio ayer: {fR(b.estresAyer)}</small>}
        </Celda>
      </div>
    </Card>
  );
}
