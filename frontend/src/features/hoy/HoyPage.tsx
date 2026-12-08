import { Link } from 'react-router';
import type { Esquemas, Vistas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { Steps } from '@/components/common/Steps';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { diasEntre, hoyIso, lunesDe } from '@/utils/dates';
import { fD, fN, fR } from '@/utils/format';
import { PasosHoy } from './PasosHoy';
import { ComoEstas, Veredicto } from './Recuperacion';

function Sesion({ v, hoy, dia }: { v: Vistas; hoy: string; dia: string }) {
  const { abrirSesion, abrirActividad } = useFicha();
  const p = v.agenda.find((d) => d.fecha === dia);
  const manana = dia !== hoy;
  return (
    <Card
      title={`${manana ? 'Mañana' : 'Hoy'} · ${fD(dia)}`}
      className="border-l-4 md:col-span-12"
      style={{ borderLeftColor: p?.color }}
    >
      {p ? (
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-2xl" aria-hidden="true">
            {p.icono || '😴'}
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-lg font-semibold">{p.titulo}</p>
            <p className="text-suave">
              {p.km ? `${fR(p.km)} km · ` : ''}
              {p.comida ? `${p.comida.kcal} kcal` : ''}
            </p>
          </div>
          <Button variante="principal" onClick={() => abrirSesion(dia)}>
            Ver sesión
          </Button>
        </div>
      ) : (
        <p className="text-lg font-semibold">Fuera del plan</p>
      )}
      {manana && (
        <div className="mt-2">
          <p className="text-suave">Hoy hecho:</p>
          <ul>
            {(v.hechas[hoy] ?? []).map((h) => (
              <li key={h.id}>
                <button type="button" className="text-acento text-left underline" onClick={() => abrirActividad(h.id)}>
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
      <Link to="/nutricion" className="text-acento underline">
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
  const p = v.agenda.find((d) => d.fecha === dia);
  const proxima = v.carreras.find((c) => c.fecha >= hoy);
  const faltan = proxima ? diasEntre(hoy, proxima.fecha) : 0;
  const semana = v.kmSemanas[lunesDe(hoy)] ?? { plan: 0, hecho: 0 };
  const ultima = v.actividad.lista[0];
  // La comida es siempre la de hoy, aunque la tarjeta de la sesión ya enseñe mañana
  const comida = alDia ? v.comidaHoy : (v.calendarioComidas?.dias[hoy]?.comida ?? null);
  const { recuperacion, pasos, sincronizacion } = v.salud;

  return (
    <>
      <p className="text-suave mt-3">
        {sincronizacion.texto}
        {sincronizacion.aviso && <b className="text-warn"> {sincronizacion.aviso}</b>}
      </p>
      <Grid>
        <Sesion v={v} hoy={hoy} dia={dia} />
        {recuperacion && <Veredicto r={recuperacion} />}
        {p && p.pasos.length > 0 && (
          <Card title="Qué hacer" className="md:col-span-6">
            <p className="text-suave">
              {dia !== hoy ? 'Mañana' : 'Hoy'} · {p.titulo}
            </p>
            <Steps color={p.color} pasos={p.pasos.map((x) => [x.titulo, x.texto] as const)} />
          </Card>
        )}
        {comida && <Comida comida={comida} />}
        <Card title="Próxima carrera" className="md:col-span-6">
          {proxima ? (
            <>
              <p className="text-lg font-semibold">{proxima.nombre}</p>
              <p className="text-suave">
                {proxima.distancia} · {fD(proxima.fecha)}
                {proxima.provisional ? ' · fecha provisional' : ''}
              </p>
              <p className="mt-2 text-3xl font-bold">{faltan === 0 ? '¡Hoy!' : `${faltan} días`}</p>
            </>
          ) : (
            <p className="text-suave">Sin carreras próximas</p>
          )}
        </Card>
        <Card title="Esta semana" className="md:col-span-6">
          <p className="text-lg font-semibold">
            {fN(semana.hecho)} <span className="text-suave text-sm">de {Math.round(semana.plan)} km</span>
          </p>
          <progress
            className="my-2 w-full"
            max={100}
            value={semana.plan ? Math.min(100, (semana.hecho / semana.plan) * 100) : 0}
            aria-label="Kilómetros de la semana frente al plan"
          />
          {ultima && (
            <p className="text-suave">
              Última actividad:{' '}
              <button type="button" className="text-acento underline" onClick={() => abrirActividad(ultima.id)}>
                {ultima.nombre || (ultima.tipo && v.actividad.tipos[ultima.tipo]?.nombre) || 'Actividad'}
              </button>{' '}
              · {fD(ultima.inicio)}
            </p>
          )}
        </Card>
        {recuperacion && <ComoEstas r={recuperacion} alDia={alDia} />}
        {pasos && <PasosHoy p={pasos} alDia={alDia} />}
      </Grid>
    </>
  );
}

export function HoyPage() {
  return <ConVistas>{(v) => <Hoy v={v} />}</ConVistas>;
}
