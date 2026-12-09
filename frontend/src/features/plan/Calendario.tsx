import { useState } from 'react';
import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { hoyIso, iso, sumarDias } from '@/utils/dates';
import { fDiaLargo, fN, fR } from '@/utils/format';
import { cn } from '@/utils/cn';

const DIAS = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'];

const moverMes = (mes: string, n: number) => {
  const [a = 0, m = 1] = mes.split('-').map(Number);
  return iso(new Date(a, m - 1 + n, 1)).slice(0, 7);
};

/** Lunes de cada semana que toca un mes. */
function semanasDe(mes: string) {
  const primero = `${mes}-01`;
  const d = new Date(`${primero}T00:00`);
  let lunes = sumarDias(primero, -((d.getDay() + 6) % 7));
  const salida: string[] = [];
  while (lunes.slice(0, 7) <= mes) {
    salida.push(lunes);
    lunes = sumarDias(lunes, 7);
  }
  return salida;
}

export function Calendario({ v }: { v: Vistas }) {
  const { mesDesde, mesHasta, kmDia } = v.planPestana;
  const hoy = hoyIso();
  const [mes, setMes] = useState(() => [hoy.slice(0, 7), mesDesde, mesHasta].sort()[1] ?? mesDesde);
  const { abrirSesion, abrirActividad } = useFicha();
  const dias = new Map(v.agenda.map((d) => [d.fecha, d]));
  const titulo = new Date(`${mes}-01T00:00`).toLocaleDateString('es', { month: 'long', year: 'numeric' });

  const abrir = (k: string) => {
    if (dias.has(k)) return abrirSesion(k);
    const hecha = v.hechas[k]?.[0];
    if (hecha) abrirActividad(hecha.id);
  };

  return (
    <Card
      title={`Calendario · ${titulo}`}
      className="md:col-span-12"
      aside={
        <span className="flex gap-1">
          <Button aria-label="Mes anterior" disabled={mes <= mesDesde} onClick={() => setMes(moverMes(mes, -1))}>
            ←
          </Button>
          <Button aria-label="Mes siguiente" disabled={mes >= mesHasta} onClick={() => setMes(moverMes(mes, 1))}>
            →
          </Button>
        </span>
      }
    >
      <div className="grid grid-cols-7 gap-1 md:grid-cols-8">
        {DIAS.map((d) => (
          <div key={d} className="text-suave text-center text-xs" aria-hidden="true">
            {d}
          </div>
        ))}
        <div className="text-suave hidden text-center text-xs md:block" aria-hidden="true">
          Semana
        </div>
        {semanasDe(mes).map((lunes) => {
          const semana = v.kmSemanas[lunes] ?? { plan: 0, hecho: 0 };
          return [
            ...DIAS.map((_, i) => {
              const k = sumarDias(lunes, i);
              const p = dias.get(k);
              const km = kmDia[k];
              const sesion = p && p.tipo !== 'rest' ? p : null;
              return (
                <button
                  key={k}
                  type="button"
                  onClick={() => abrir(k)}
                  disabled={!p && !v.hechas[k]}
                  aria-label={`${fDiaLargo(k)}${p ? `: ${p.titulo}` : ''}${km != null ? `, ${fN(km)} km hechos` : ''}`}
                  aria-current={k === hoy ? 'date' : undefined}
                  className={cn(
                    'bg-tarjeta border-borde flex min-h-16 min-w-0 flex-col items-stretch gap-0.5 overflow-hidden rounded-lg border p-1 text-left',
                    k.slice(0, 7) !== mes && 'bg-fondo border-dashed',
                    k === hoy && 'border-acento border-2',
                    p?.tipo === 'r' && 'border-bad',
                    p?.club && 'border-club',
                  )}
                >
                  <span className="text-suave text-xs">{Number(k.slice(8))}</span>
                  {sesion && (
                    <span className="min-w-0 border-l-2 pl-1 text-[11px]" style={{ borderColor: sesion.color }}>
                      {sesion.club && <em className="text-club block font-bold not-italic">CLUB</em>}
                      <span className="hidden truncate sm:block">{sesion.titulo}</span>
                      <b>
                        {sesion.icono}
                        {sesion.km ? ` ${fR(sesion.km)}` : ''}
                      </b>
                    </span>
                  )}
                  {km != null && <span className="text-ok text-[11px]">✓ {fN(km)}</span>}
                </button>
              );
            }),
            <div
              key={`${lunes}-total`}
              className="text-suave col-span-7 text-right text-xs md:col-span-1 md:text-center"
            >
              <b>{semana.plan ? `${Math.round(semana.plan)} km` : semana.hecho ? fN(semana.hecho) : '–'}</b>{' '}
              <span>
                {semana.plan ? (semana.hecho ? `${fN(semana.hecho)} hechos` : 'plan') : semana.hecho ? 'km hechos' : ''}
              </span>
            </div>,
          ];
        })}
      </div>
      <p className="text-suave mt-2 text-xs">
        Pulsa un día para ver qué hacer · ⚡ calidad · 🏃 rodaje · 🛣️ larga · 🔥 funcional · 💪 funcional fuerza · 🧘
        Pilates · 🚴 cycling · 🥾 libre · 🏋️ fuerza · 🏁 carrera · ✓ hecho · CLUB en lila: entrenamiento con el club
      </p>
    </Card>
  );
}
