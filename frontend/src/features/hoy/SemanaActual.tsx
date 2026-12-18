import { BedDouble, CalendarDays, Dumbbell, Footprints } from 'lucide-react';
import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { useFicha } from '@/features/fichas/useFicha';
import { cn } from '@/utils/cn';
import { lunesDe, sumarDias } from '@/utils/dates';
import { fN, fR } from '@/utils/format';

const DIAS = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'];

export function IconoSesion({
  tipo,
  titulo,
  className,
}: {
  tipo: string | null;
  titulo: string | null;
  className?: string;
}) {
  if (tipo === 'rest') return <BedDouble className={className} aria-hidden="true" />;
  if (/fuerza/i.test(titulo ?? '')) return <Dumbbell className={className} aria-hidden="true" />;
  return <Footprints className={className} aria-hidden="true" />;
}

/** Lunes a domingo de la semana en curso, con lo previsto en cada día y los kilómetros de la semana. */
export function SemanaActual({ v, hoy }: { v: Vistas; hoy: string }) {
  const { abrirSesion } = useFicha();
  const lunes = lunesDe(hoy);
  const semana = v.kmSemanas[lunes] ?? { plan: 0, hecho: 0 };
  const pct = semana.plan ? Math.min(100, Math.round((semana.hecho / semana.plan) * 100)) : 0;
  const numero = v.agenda.find((d) => d.fecha === hoy)?.semana;
  return (
    <Card
      title="Semana actual"
      icono={<CalendarDays className="size-4" />}
      aside={numero ? <span className="text-suave text-xs font-normal">Sem. {numero}</span> : undefined}
      className="md:col-span-5"
    >
      <ul className="grid grid-cols-7 gap-1.5">
        {DIAS.map((nombre, i) => {
          const fecha = sumarDias(lunes, i);
          const d = v.agenda.find((x) => x.fecha === fecha);
          const actual = fecha === hoy;
          const publicadas = v.planPestana.diasPorFecha[fecha]?.sesiones.filter((s) => s.origen !== 'base') ?? [];
          // Con la previsión en descanso, manda lo que hay en el plan de Garmin o de Entrenamientos
          const delPlan = !v.planPestana.diasPorFecha[fecha]?.sesiones.some((s) => s.origen === 'base');
          const propia = !d || d.tipo === 'rest' || delPlan ? publicadas[0] : undefined;
          const otras = publicadas.slice(propia ? 1 : 0);
          return (
            <li key={fecha}>
              <button
                type="button"
                onClick={() => abrirSesion(fecha)}
                aria-current={actual ? 'date' : undefined}
                aria-label={`${nombre} ${Number(fecha.slice(8))}: ${propia?.titulo ?? (d ? d.titulo : 'sin plan')}${d?.km ? `, ${fR(d.km)} km` : ''}${otras.map((s) => `, además ${s.titulo}`).join('')}`}
                className={cn(
                  'bg-tarjeta2 border-borde flex w-full flex-col items-center gap-1 rounded-xl border px-1 py-2 text-center text-[11px] leading-tight',
                  actual && 'border-acento shadow-[0_0_0_1px_var(--ac)]',
                )}
              >
                <span className="text-suave">{nombre}</span>
                <b className="text-sm">{Number(fecha.slice(8))}</b>
                {propia ? (
                  <IconoSesion tipo={null} titulo={propia.titulo} className="text-acento size-[18px]" />
                ) : d ? (
                  <IconoSesion tipo={d.tipo} titulo={d.titulo} className="text-acento size-[18px]" />
                ) : (
                  <span className="size-[18px]" />
                )}
                <span className="text-suave max-w-full truncate">
                  {propia
                    ? propia.titulo
                    : d
                      ? d.km
                        ? `${fR(d.km)} km`
                        : d.tipo === 'rest'
                          ? 'Descanso'
                          : d.titulo
                      : '–'}
                </span>
                {otras.length > 0 && <span className="text-acento">+{otras.length}</span>}
              </button>
            </li>
          );
        })}
      </ul>
      <dl className="bg-tarjeta2 border-borde mt-3 grid grid-cols-3 divide-x divide-[var(--bd)] rounded-xl border py-2.5 text-center">
        <div>
          <dt className="text-suave text-xs">Planificado</dt>
          <dd className="text-lg font-semibold">
            {fN(semana.plan)} <small className="text-suave text-xs font-normal">km</small>
          </dd>
        </div>
        <div>
          <dt className="text-suave text-xs">Realizado</dt>
          <dd className="text-lg font-semibold">
            {fN(semana.hecho)} <small className="text-suave text-xs font-normal">km</small>
          </dd>
        </div>
        <div className="px-2">
          <dt className="text-suave text-xs">Cumplimiento</dt>
          <dd className="text-lg font-semibold">{pct} %</dd>
        </div>
      </dl>
      <progress className="mt-2 w-full" max={100} value={pct} aria-label="Kilómetros de la semana frente al plan" />
    </Card>
  );
}
