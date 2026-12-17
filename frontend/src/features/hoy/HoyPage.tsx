import { Calendar, Info, Route, Timer, Trophy, TrendingUp } from 'lucide-react';
import { Link } from 'react-router';
import type { Esquemas, Vistas } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { AlEntrarEnPantalla } from '@/components/common/AlEntrarEnPantalla';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { Steps } from '@/components/common/Steps';
import { Button } from '@/components/ui/button';
import { useEstado } from '@/data/queries';
import { useFicha } from '@/features/fichas/useFicha';
import { CUMPLIMIENTO, PENDIENTE } from '@/features/plan/dia';
import { diasEntre, hoyIso } from '@/utils/dates';
import { fD, fN, fR } from '@/utils/format';
import { KpiRow } from './KpiRow';
import { PasosHoy } from './PasosHoy';
import { Recalcular } from './Recalcular';
import { ComoEstas, Veredicto } from './Recuperacion';
import { IconoSesion, SemanaActual } from './SemanaActual';

function Entrenamiento({ v, hoy, dia }: { v: Vistas; hoy: string; dia: string }) {
  const { abrirSesion, abrirActividad, abrirEntrada } = useFicha();
  const p = v.agenda.find((d) => d.fecha === dia);
  const delDia = v.planPestana.diasPorFecha[dia];
  // Lo publicado desde Entrenamientos (spec 0099), además de la previsión del plan
  const publicadas = [...(delDia?.sesiones ?? []), ...(delDia?.pendientes ?? [])].filter((s) => s.origen !== 'base');
  const manana = dia !== hoy;
  // El día sale de las sesiones del plan: la previsión no tiene entrada propia en PLAN
  const enDescanso = publicadas.length > 0 && !delDia?.sesiones.some((s) => s.origen === 'base');
  const r = v.salud.recuperacion;
  const estado = !p
    ? null
    : p.hecho
      ? 'Hecho'
      : p.pendiente
        ? 'Pendiente'
        : p.tipo === 'rest' && !publicadas.length
          ? 'Descanso'
          : 'Planificado';
  return (
    <Card
      title={`${manana ? 'Mañana' : 'Hoy'} · ${fD(dia)}`}
      icono={p ? <IconoSesion tipo={p.tipo} titulo={p.titulo} className="size-4" /> : undefined}
      aside={
        estado && (
          <span className="border-acento/40 bg-acento/10 text-acento rounded-full border px-2.5 py-0.5 text-xs font-medium">
            {estado}
          </span>
        )
      }
      className="border-l-4 md:col-span-7"
      style={{ borderLeftColor: p?.color }}
    >
      {p ? (
        <>
          <div className="flex flex-wrap items-start gap-3">
            <div className="min-w-0 flex-1">
              <p className="text-2xl leading-tight font-bold">
                {p.tipo === 'rest' && enDescanso ? publicadas.map((s) => s.titulo).join(' + ') : p.titulo}
              </p>
              {!enDescanso && p.macro && <p className="text-suave mt-0.5">{p.macro}</p>}
              <p className="text-suave mt-2.5 flex flex-wrap items-center gap-x-5 gap-y-1">
                {p.km > 0 && (
                  <span className="text-texto inline-flex items-center gap-1.5">
                    <Route className="text-suave size-4" aria-hidden="true" />
                    {fR(p.km)} km
                  </span>
                )}
                {p.comida && (
                  <span className="text-texto inline-flex items-center gap-1.5">
                    <Timer className="text-suave size-4" aria-hidden="true" />
                    {p.comida.kcal} kcal
                  </span>
                )}
              </p>
            </div>
            <Button variante="principal" className="bg-boton border-boton text-white" onClick={() => abrirSesion(dia)}>
              Ver sesión
            </Button>
          </div>
          {!enDescanso && p.pasos.length > 0 && (
            <div className="mt-3">
              <h3 className="mb-1 text-sm font-semibold">Pasos del entrenamiento</h3>
              <Steps color={p.color} pasos={p.pasos.map((x) => [x.titulo, x.texto] as const)} />
            </div>
          )}
        </>
      ) : (
        !publicadas.length && <p className="text-lg font-semibold">Fuera del plan</p>
      )}
      {publicadas.length > 0 && (
        <div className="mt-3">
          <h3 className="mb-1 text-sm font-semibold">{p && !enDescanso ? 'Además' : 'En el plan'}</h3>
          <ul>
            {publicadas.map((s) => (
              <li key={s.id}>
                <button
                  type="button"
                  className="text-acento min-h-6 text-left underline"
                  onClick={() => abrirEntrada(dia, s.id)}
                >
                  {s.icono} {s.titulo}
                </button>{' '}
                <span className={s.aviso ? 'text-warn' : 'text-suave'}>
                  {PENDIENTE[s.estado] ?? CUMPLIMIENTO[s.cumplimiento]}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
      {r && (
        <div className="bg-tarjeta2 border-borde mt-3 flex items-start gap-2.5 rounded-xl border p-3 text-sm">
          <Info className="text-acento mt-0.5 size-4 shrink-0" aria-hidden="true" />
          <p>
            <b>Recomendación · {r.titulo}.</b>{' '}
            <span className="text-suave">{r.motivos.length ? `Motivo: ${r.motivos.join(' · ')}` : r.texto}</span>
          </p>
        </div>
      )}
      {manana && (
        <div className="mt-3">
          <p className="text-suave">Hoy hecho:</p>
          <ul>
            {(v.hechas[hoy] ?? []).map((h) => (
              <li key={h.id}>
                <button
                  type="button"
                  className="text-acento min-h-6 text-left underline"
                  onClick={() => abrirActividad(h.id)}
                >
                  {h.texto}
                </button>
              </li>
            ))}
          </ul>
          <button type="button" className="text-suave mt-1 underline" onClick={() => abrirSesion(hoy)}>
            Ver el plan de hoy
          </button>
        </div>
      )}
    </Card>
  );
}

function Evolucion({ v }: { v: Vistas }) {
  const s = v.forma.series;
  if (s.inicio.length < 2) {
    return (
      <Card title="Evolución de la forma" icono={<TrendingUp className="size-4" />} className="md:col-span-7">
        <p className="text-suave">
          Aún no hay suficientes carreras para dibujar la evolución. Aparecerá tras sincronizar.
        </p>
      </Card>
    );
  }
  return (
    <Card title="Evolución de la forma" icono={<TrendingUp className="size-4" />} className="md:col-span-7">
      <AlEntrarEnPantalla alto={230}>
        <TimeSeriesChart
          titulo="Evolución de la forma · FC media y eficiencia en carrera"
          alto={230}
          ejesPropios
          x={s.inicio.map((i) => fD(i))}
          series={[
            { nombre: 'FC media', color: 'var(--c-carga)', y: s.fc, formato: (n) => `${Math.round(n)} ppm` },
            { nombre: 'Eficiencia (m/latido)', color: 'var(--c-vfc)', y: s.efMedia, formato: (n) => `${fN(n, 2)} m` },
          ]}
        />
      </AlEntrarEnPantalla>
      <p className="text-suave text-xs">Series de las carreras; la carga aguda y crónica no llegan como serie.</p>
    </Card>
  );
}

function Competicion({ v, hoy }: { v: Vistas; hoy: string }) {
  const proxima = v.carreras.find((c) => c.fecha >= hoy);
  const faltan = proxima ? diasEntre(hoy, proxima.fecha) : 0;
  return (
    <Card title="Próxima competición" icono={<Trophy className="size-4" />} className="md:col-span-5">
      {proxima ? (
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <p className="text-xl leading-tight font-semibold">{proxima.nombre}</p>
            <p className="text-suave mt-2 flex items-center gap-2">
              <Calendar className="size-4" aria-hidden="true" />
              {fD(proxima.fecha)}
              {proxima.provisional ? ' · fecha provisional' : ''}
            </p>
            <p className="text-suave mt-1 flex items-center gap-2">
              <Route className="size-4" aria-hidden="true" />
              {proxima.distancia}
            </p>
          </div>
          <div className="bg-tarjeta2 border-borde shrink-0 rounded-xl border px-4 py-2 text-center">
            <b className="block text-3xl leading-none">{faltan === 0 ? '¡Hoy!' : faltan}</b>
            {faltan !== 0 && <span className="text-suave text-sm">días</span>}
          </div>
        </div>
      ) : (
        <p className="text-suave">Sin carreras próximas</p>
      )}
    </Card>
  );
}

function Comida({ comida }: { comida: Esquemas['ComidaDia'] }) {
  return (
    <Card title="Qué comer hoy" className="md:col-span-6">
      <p className="text-suave mb-2">{comida.tipo}</p>
      <Metrics>
        {comida.kp.map(([valor, texto]) => (
          <Metric key={texto} valor={valor} texto={texto} />
        ))}
      </Metrics>
      {comida.sinDeficit && <p className="mt-2">{comida.sinDeficit}</p>}
      <Steps color={comida.col} pasos={comida.menu} />
      <p className="text-suave text-xs">{comida.aviso}</p>
      <Link to="/nutricion" className="text-acento inline-block min-h-6 underline">
        Ver Nutrición
      </Link>
    </Card>
  );
}

function Hoy({ v }: { v: Vistas }) {
  const { abrirActividad } = useFicha();
  const hoy = hoyIso();
  const alDia = v.hoy === hoy;
  const dia = v.agenda.find((d) => d.fecha === hoy)?.tarjeta ?? hoy;
  const ultima = v.actividad.lista[0];
  // La comida es siempre la de hoy, aunque la tarjeta de la sesión ya enseñe mañana
  const comida = alDia ? v.comidaHoy : (v.calendarioComidas?.dias[hoy]?.comida ?? null);
  const { recuperacion, pasos, sincronizacion } = v.salud;
  // Spec 0106: recalcular sincroniza y escribe en Garmin; solo lo ve la cuenta que puede (el servidor lo decide igual)
  const capacidades = useEstado().data?.capabilities;

  return (
    <>
      <div className="mt-4">{capacidades?.sincronizar === true && <Recalcular />}</div>
      {sincronizacion.aviso && (
        <p className="text-warn mt-3">
          <b>{sincronizacion.aviso}</b>
        </p>
      )}
      <KpiRow v={v} />
      <Grid>
        <Entrenamiento v={v} hoy={hoy} dia={dia} />
        <SemanaActual v={v} hoy={hoy} />
        <Evolucion v={v} />
        <Competicion v={v} hoy={hoy} />
        {recuperacion && <Veredicto r={recuperacion} />}
        {comida && <Comida comida={comida} />}
        {ultima && (
          <Card title="Última actividad" className="md:col-span-6">
            <button
              type="button"
              className="text-acento min-h-6 text-left underline"
              onClick={() => abrirActividad(ultima.id)}
            >
              {ultima.nombre || (ultima.tipo && v.actividad.tipos[ultima.tipo]?.nombre) || 'Actividad'}
            </button>{' '}
            <span className="text-suave">· {fD(ultima.inicio)}</span>
          </Card>
        )}
        {recuperacion && <ComoEstas r={recuperacion} alDia={alDia} />}
        {pasos && <PasosHoy p={pasos} alDia={alDia} />}
      </Grid>
    </>
  );
}

export function HoyPage() {
  return <ConVistas>{(v) => <Hoy v={v} />}</ConVistas>;
}
