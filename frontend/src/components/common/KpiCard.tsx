import type { ReactNode } from 'react';
import { cn } from '@/utils/cn';

export type Tono = 'vo2' | 'vfc' | 'bb' | 'carga' | 'sueno' | 'ok' | 'warn' | 'bad';
const TONO: Record<Tono, { texto: string; fondo: string; var: string }> = {
  vo2: { texto: 'text-vo2', fondo: 'bg-vo2/15', var: 'var(--c-vo2)' },
  vfc: { texto: 'text-vfc', fondo: 'bg-vfc/15', var: 'var(--c-vfc)' },
  bb: { texto: 'text-bb', fondo: 'bg-bb/15', var: 'var(--c-bb)' },
  carga: { texto: 'text-carga', fondo: 'bg-carga/15', var: 'var(--c-carga)' },
  sueno: { texto: 'text-sueno', fondo: 'bg-sueno/15', var: 'var(--c-sueno)' },
  ok: { texto: 'text-ok', fondo: 'bg-ok/15', var: 'var(--ok)' },
  warn: { texto: 'text-warn', fondo: 'bg-warn/15', var: 'var(--warn)' },
  bad: { texto: 'text-bad', fondo: 'bg-bad/15', var: 'var(--bad)' },
};
export const colorTono = (t: Tono) => TONO[t].var;

/** Línea suave con relleno, solo decorativa: el dato real está escrito al lado. */
export function Sparkline({ valores, tono }: { valores: (number | null)[]; tono: Tono }) {
  const v = valores.filter((x): x is number => x != null);
  if (v.length < 2) return null;
  const [min, max] = [Math.min(...v), Math.max(...v)];
  const span = max - min || 1;
  const W = 120;
  const H = 36;
  const puntos = v.map((x, i) => [(i / (v.length - 1)) * W, H - 4 - ((x - min) / span) * (H - 10)] as const);
  const linea = puntos.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
  const id = `sp-${tono}`;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="mt-1 h-9 w-full" preserveAspectRatio="none" aria-hidden="true">
      <defs>
        <linearGradient id={id} x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stopColor={TONO[tono].var} stopOpacity=".35" />
          <stop offset="1" stopColor={TONO[tono].var} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={`${linea} L${W} ${H} L0 ${H} Z`} fill={`url(#${id})`} />
      <path
        d={linea}
        fill="none"
        stroke={TONO[tono].var}
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}

/** Barras pequeñas, solo decorativas. */
export function MiniBarras({ valores, tono }: { valores: (number | null)[]; tono: Tono }) {
  const v = valores.map((x) => x ?? 0);
  const max = Math.max(...v, 1);
  if (!v.some(Boolean)) return null;
  return (
    <div className="mt-1.5 flex h-8 items-end gap-[3px]" aria-hidden="true">
      {v.map((x, i) => (
        <i
          key={i}
          className="flex-1 rounded-sm"
          style={{
            height: `${Math.max(12, (x / max) * 100)}%`,
            background: TONO[tono].var,
            opacity: 0.45 + 0.55 * (x / max),
          }}
        />
      ))}
    </div>
  );
}

/** Aro de estado, solo decorativo. */
export function Aro({ tono, children }: { tono: Tono; children: ReactNode }) {
  return (
    <span
      className="relative mt-1 grid size-14 place-items-center rounded-full"
      style={{ background: `conic-gradient(${TONO[tono].var} 0 100%)` }}
      aria-hidden="true"
    >
      <span className="bg-tarjeta grid size-[calc(100%-10px)] place-items-center rounded-full text-[10px] font-semibold">
        {children}
      </span>
    </span>
  );
}

type Props = {
  titulo: string;
  icono: ReactNode;
  tono: Tono;
  /** Valor principal ya formateado; null: sin dato. */
  valor: ReactNode;
  unidad?: string;
  detalle?: ReactNode;
  pie?: ReactNode;
  className?: string;
};

/** Tarjeta de un indicador: icono, nombre, cifra grande con su unidad y, debajo, tendencia o estado. */
export function KpiCard({ titulo, icono, tono, valor, unidad, detalle, pie, className }: Props) {
  return (
    <article
      className={cn(
        'bg-tarjeta border-borde shadow-tarjeta min-w-0 rounded-[var(--radius-tarjeta)] border p-3.5',
        className,
      )}
    >
      <header className="flex items-center gap-2.5">
        <span
          className={cn('grid size-9 shrink-0 place-items-center rounded-full', TONO[tono].fondo, TONO[tono].texto)}
          aria-hidden="true"
        >
          {icono}
        </span>
        <h2 className="text-sm leading-tight font-semibold">{titulo}</h2>
      </header>
      <p className="mt-2 flex flex-wrap items-baseline gap-x-1.5 leading-none">
        {valor == null ? (
          <span className="text-suave text-base font-medium">Sin datos</span>
        ) : (
          <>
            <b className="text-[28px] font-bold tracking-tight">{valor}</b>
            {unidad && <span className="text-suave text-sm">{unidad}</span>}
          </>
        )}
      </p>
      {detalle && <p className="mt-1.5 text-xs font-medium">{detalle}</p>}
      {pie}
    </article>
  );
}
