import { Activity, HeartPulse, Layers, Leaf, Moon, Zap } from 'lucide-react';
import type { Vistas } from '@/api/types';
import { Aro, KpiCard, MiniBarras, Sparkline, type Tono } from '@/components/common/KpiCard';
import { fH, fN, fR } from '@/utils/format';

const SIGNO = (d: number) => (d > 0 ? '↑ +' : d < 0 ? '↓ −' : '= ');
const color = (d: number) => (d > 0 ? 'text-ok' : d < 0 ? 'text-bad' : 'text-suave');

function Delta({ d, unidad, de }: { d: number; unidad: string; de: string }) {
  return (
    <span className={color(d)}>
      {SIGNO(d)}
      {d === 0 ? 'sin cambio' : `${fR(Math.abs(Math.round(d * 10) / 10))}${unidad}`}{' '}
      <span className="text-suave font-normal">{de}</span>
    </span>
  );
}

const ESTADO_TONO: Record<string, Tono> = { ok: 'ok', warn: 'warn', bad: 'bad', neutral: 'bb' };
const ESTADO_TEXTO: Record<string, string> = { ok: 'Buena', warn: 'Atención', bad: 'Floja', neutral: 'Sin valorar' };

/** Los seis indicadores de arriba de Hoy. Todo sale de las vistas que ya llegan; si un dato falta, lo dice. */
export function KpiRow({ v }: { v: Vistas }) {
  const { vo2 } = v.forma;
  const r = v.salud.recuperacion;
  const dias = v.forma.salud30;
  const aguda = v.forma.estado?.filas.find(([, t]) => /aguda/i.test(t));
  const razon = v.forma.estado?.filas.find(([, t]) => /habitual/i.test(t) && /reciente/i.test(t));
  const tonoRec = r ? (ESTADO_TONO[r.estado] ?? 'bb') : 'bb';
  const icono = 'size-[18px]';

  return (
    <section aria-label="Indicadores de hoy" className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
      <KpiCard
        titulo="VO₂ máx"
        icono={<Activity className={icono} />}
        tono="vo2"
        valor={vo2 ? fR(vo2.valor) : null}
        unidad="ml/kg/min"
        detalle={vo2 && <Delta d={vo2.tresMeses.d} unidad="" de="en 3 meses" />}
        pie={vo2 && <Sparkline valores={vo2.serie.map((p) => p.valor)} tono="vo2" />}
      />
      <KpiCard
        titulo="VFC nocturna"
        icono={<HeartPulse className={icono} />}
        tono="vfc"
        valor={r?.vfc ? fR(r.vfc.ms) : null}
        unidad="ms"
        detalle={
          r?.vfc?.media7 != null && r.vfc.ms != null ? (
            <Delta d={r.vfc.ms - r.vfc.media7} unidad=" ms" de="vs media 7 días" />
          ) : (
            r?.vfc && <span className="text-suave">{r.vfc.estado}</span>
          )
        }
        pie={<Sparkline valores={dias.map((d) => d.vfc ?? null)} tono="vfc" />}
      />
      <KpiCard
        titulo="Body Battery"
        icono={<Zap className={icono} />}
        tono="bb"
        valor={r ? fR(r.bb.valor) : null}
        unidad="/100"
        detalle={
          r && (
            <span className="text-suave font-normal">
              {r.bb.despertar ? 'al despertar' : 'máx. del día'} · mín. {fR(r.bb.min)}
            </span>
          )
        }
      />
      <KpiCard
        titulo="Carga aguda"
        icono={<Layers className={icono} />}
        tono="carga"
        valor={aguda ? aguda[0] : null}
        detalle={
          razon && (
            <span className="text-suave font-normal">
              {razon[1]}: {razon[0]}
            </span>
          )
        }
      />
      <KpiCard
        titulo="Recuperación"
        icono={<Leaf className={icono} />}
        tono={tonoRec}
        valor={r ? (ESTADO_TEXTO[r.estado] ?? 'Sin valorar') : null}
        detalle={r && <span className="text-suave font-normal">{r.titulo}</span>}
        pie={r && <Aro tono={tonoRec}>●</Aro>}
      />
      <KpiCard
        titulo="Sueño"
        icono={<Moon className={icono} />}
        tono="sueno"
        valor={r?.sueno ? fH(r.sueno.h) : null}
        detalle={
          r?.sueno?.pts != null && (
            <span>
              Calidad: <b>{fN(r.sueno.pts, 0)}/100</b>
            </span>
          )
        }
        pie={<MiniBarras valores={dias.slice(-14).map((d) => d.sueno_h ?? null)} tono="sueno" />}
      />
    </section>
  );
}
