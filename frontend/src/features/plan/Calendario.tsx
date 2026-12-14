import { useState } from 'react';
import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { entrenamientos, procedencia, PENDIENTE } from './dia';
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
  const dias = v.planPestana.diasPorFecha;
  const titulo = new Date(`${mes}-01T00:00`).toLocaleDateString('es', { month: 'long', year: 'numeric' });

  const abrir = (k: string) => {
    const d = dias[k];
    if (!d) return;
    const [unica, ...mas] = d.actividadesIds;
    // Sin sesiones y con una sola actividad no hace falta la lista del día
    if (!d.sesiones.length && !d.pendientes.length) {
      if (unica != null && !mas.length) return abrirActividad(unica);
      if (unica == null) return;
    }
    abrirSesion(k);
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
              const d = dias[k];
              const km = kmDia[k];
              const sesiones = d ? entrenamientos(d.sesiones) : [];
              const pendientes = d?.pendientes ?? [];
              const actividades = d?.actividadesIds.length ?? 0;
              const vacio = !d || (!d.sesiones.length && !pendientes.length && !actividades);
              const descripcion = [
                ...sesiones.map((s) => `${s.titulo} (${procedencia(s)})`),
                ...pendientes.map((s) => `${s.titulo}, ${PENDIENTE[s.estado] ?? 'sin confirmar'}`),
                ...(sesiones.length || pendientes.length ? [] : (d?.sesiones.map((s) => s.titulo) ?? [])),
              ];
              return (
                <button
                  key={k}
                  type="button"
                  onClick={() => abrir(k)}
                  disabled={vacio}
                  aria-label={`${fDiaLargo(k)}${descripcion.length ? `: ${descripcion.join('; ')}` : ''}${
                    km != null ? `, ${fN(km)} km hechos` : actividades ? `, ${actividades} actividades` : ''
                  }`}
                  aria-current={k === hoy ? 'date' : undefined}
                  className={cn(
                    'bg-tarjeta border-borde flex min-h-16 min-w-0 flex-col items-stretch gap-0.5 overflow-hidden rounded-lg border p-1 text-left',
                    k.slice(0, 7) !== mes && 'bg-fondo border-dashed',
                    k === hoy && 'border-acento border-2',
                    sesiones.some((s) => s.tipo === 'r') && 'border-bad',
                    sesiones.some((s) => s.club) && 'border-club',
                  )}
                >
                  <span className="text-suave text-xs">{Number(k.slice(8))}</span>
                  {sesiones.length > 1 && <b className="text-[11px] sm:hidden">{sesiones.length} ses.</b>}
                  {sesiones.map((s) => (
                    <span
                      key={s.id}
                      className={cn('min-w-0 border-l-2 pl-1 text-[11px]', sesiones.length > 1 && 'hidden sm:block')}
                      style={{ borderColor: s.color }}
                    >
                      {s.club && <em className="text-club block font-bold not-italic">CLUB</em>}
                      <span className="hidden truncate sm:block">{s.titulo}</span>
                      {s.origen === 'publicacion' && (
                        <span className="text-suave hidden truncate sm:block">Publicada</span>
                      )}
                      <b>
                        {s.icono}
                        {s.km ? ` ${fR(s.km)}` : ''}
                      </b>
                    </span>
                  ))}
                  {pendientes.length > 0 && (
                    <span className="text-warn text-[11px]">
                      ⚠{' '}
                      {pendientes.every((s) => s.estado === 'cancelada')
                        ? 'cancelada'
                        : pendientes.every((s) => s.estado === 'creada_sin_programar')
                          ? 'sin programar'
                          : 'sin confirmar'}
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
        Pilates · 🚴 cycling · 🥾 libre · 🏋️ fuerza · 🏁 carrera · 📋 publicada · ✓ hecho · CLUB en lila: entrenamiento
        con el club
      </p>
    </Card>
  );
}
