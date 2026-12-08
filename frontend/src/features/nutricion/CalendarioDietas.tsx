// Calendario de comidas y menú del día elegido: vienen ya calculados.
import { useState } from 'react';
import type { Vistas } from '@/api/types';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { EmptyState } from '@/components/common/States';
import { Steps } from '@/components/common/Steps';
import { Button } from '@/components/ui/button';
import { cn } from '@/utils/cn';
import { hoyIso } from '@/utils/dates';

export function CalendarioDietas({ v }: { v: Vistas }) {
  const C = v.calendarioComidas;
  const hoy = hoyIso();
  const claves = C ? Object.keys(C.dias).sort() : [];
  const inicial = C?.dias[hoy] ? hoy : (claves.find((k) => k > hoy) ?? claves.at(-1) ?? hoy);
  const [dia, setDia] = useState(inicial);
  const [mes, setMes] = useState(inicial.slice(0, 7));
  if (!C || !claves.length) return <EmptyState>El plan no tiene días.</EmptyState>;
  const i = Math.max(
    0,
    C.meses.findIndex((m) => m.mes === mes),
  );
  const m = C.meses[i];
  const elegido = C.dias[dia];
  if (!m) return null;
  // La comida de hoy dice «Hoy sin déficit» solo si las vistas son de hoy
  const comida = dia === hoy && v.hoy === hoy ? v.comidaHoy : elegido?.comida;
  const mover = (n: number) => {
    const destino = C.meses[i + n];
    if (destino) setMes(destino.mes);
  };

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div className="min-w-0">
        <div className="mb-2 flex items-center gap-2">
          <Button aria-label="Mes anterior" disabled={i === 0} onClick={() => mover(-1)}>
            ‹
          </Button>
          <b aria-live="polite">{m.titulo}</b>
          <Button aria-label="Mes siguiente" disabled={i >= C.meses.length - 1} onClick={() => mover(1)}>
            ›
          </Button>
          <Button
            onClick={() => {
              setDia(inicial);
              setMes(inicial.slice(0, 7));
            }}
          >
            Hoy
          </Button>
        </div>
        <div className="grid grid-cols-7 gap-1">
          {['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'].map((d) => (
            <span key={d} className="text-suave text-center text-xs" aria-hidden="true">
              {d}
            </span>
          ))}
          {m.semanas.flat().map((x, n) =>
            x ? (
              <button
                key={x.fecha}
                type="button"
                disabled={!x.col}
                aria-label={x.etiqueta}
                aria-pressed={x.fecha === dia}
                aria-current={x.fecha === hoy ? 'date' : undefined}
                onClick={() => setDia(x.fecha)}
                className={cn(
                  'border-borde min-w-0 overflow-hidden rounded-lg border border-t-4 p-1 text-left disabled:opacity-50',
                  x.fecha === dia && 'bg-fondo outline-acento outline-2',
                  x.fecha === hoy && 'font-bold',
                )}
                style={x.col ? { borderTopColor: x.col } : undefined}
              >
                <b className="block">{x.dia}</b>
                <small className="text-suave block truncate text-[10px]">{x.tipo || '–'}</small>
              </button>
            ) : (
              <span key={`hueco-${n}`} />
            ),
          )}
        </div>
        <div className="text-suave mt-2 flex flex-wrap gap-3 text-xs">
          {C.leyenda.map(([color, nombre]) => (
            <span key={nombre}>
              <i className="mr-1 inline-block size-2.5 rounded-sm" style={{ background: color }} />
              {nombre}
            </span>
          ))}
        </div>
      </div>
      {elegido && comida && (
        <div className="min-w-0 border-l-4 pl-3" style={{ borderColor: comida.col }} aria-live="polite">
          <b className="text-lg">{elegido.titulo}</b>
          <p className="text-suave">
            {comida.tipo} · {elegido.sesion}
          </p>
          <Metrics>
            {comida.kp.map(([valor, texto]) => (
              <Metric key={texto} valor={valor} texto={texto} />
            ))}
          </Metrics>
          {comida.sinDeficit && <p className="text-suave">➕ {comida.sinDeficit}</p>}
          <Steps color={comida.col} pasos={comida.menu} />
          <p className="text-suave mt-2">{comida.aviso}</p>
        </div>
      )}
    </div>
  );
}
