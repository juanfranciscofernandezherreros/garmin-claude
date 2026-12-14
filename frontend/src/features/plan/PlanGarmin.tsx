// El calendario de Garmin dentro de PLAN (spec 0100): descargarlo (solo lectura), ver lo descargado y llegar a la
// sincronización, al historial y a lo que está sin resolver. No toca la previsión base.
import { useState } from 'react';
import { comoApiError } from '@/api/errors';
import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Input } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import { textoPaso } from '@/features/entrenamientos/pasos';
import { hoyIso, sumarDias } from '@/utils/dates';
import { fDiaLargo, fFechaHora } from '@/utils/format';
import { descargarPlan, type SesionGarmin } from './api';
import { ComparacionPlanGarmin } from './ComparacionPlanGarmin';
import { HistorialSincronizacion } from './HistorialSincronizacion';
import { useEstadoGarmin, useRecargaPlanGarmin } from './usePlanGarmin';

function Sesion({ s }: { s: SesionGarmin }) {
  return (
    <li className="border-borde rounded-lg border p-3">
      <p className="font-semibold break-words">{s.titulo}</p>
      <p className="text-suave text-sm">
        {fDiaLargo(s.fecha)} · Garmin · {s.deporte === 'carrera' ? 'carrera' : 'otro deporte'}
        {s.cancelada ? ' · cancelada' : ''}
      </p>
      {s.pasos ? (
        <ol className="list-decimal pl-5 text-sm">
          {s.pasos.map((p, i) => (
            <li key={i} className="break-words">
              {textoPaso(p)}
            </li>
          ))}
        </ol>
      ) : (
        <p className="text-warn text-sm">Detalle incompleto: Garmin no entrega los pasos.</p>
      )}
    </li>
  );
}

export function PlanGarmin({ v }: { v: Vistas }) {
  const [desde, setDesde] = useState(hoyIso);
  const [hasta, setHasta] = useState(() => sumarDias(hoyIso(), 27));
  const [descargando, setDescargando] = useState(false);
  const [aviso, setAviso] = useState('');
  const recargar = useRecargaPlanGarmin();
  const { data: estado, error } = useEstadoGarmin();
  const garmin = v.planPestana.garmin;
  const sesiones = (garmin?.sesiones ?? []).filter((s) => s.fecha >= desde && s.fecha <= hasta);
  const descarga = estado?.descarga ?? garmin?.descarga;
  const valido = desde !== '' && hasta !== '' && desde <= hasta;

  const descargar = async () => {
    setAviso('');
    setDescargando(true);
    try {
      const r = await descargarPlan({ desde, hasta });
      setAviso(
        `Descargadas ${r.sesiones.length} sesiones.${
          r.descartadas ? ` ${r.descartadas} sin fecha legible no se han guardado.` : ''
        }`,
      );
    } catch (e) {
      setAviso(comoApiError(e).message);
    } finally {
      await recargar();
      setDescargando(false);
    }
  };

  return (
    <>
      <Card title="Calendario de Garmin" className="md:col-span-12">
        {estado && (
          <p className="mb-2 flex flex-wrap gap-x-4 gap-y-1">
            <a className="underline" href="#garmin-historial" onClick={irA('garmin-historial')}>
              Pendientes: {estado.pendientes}
            </a>
            <a className="underline" href="#garmin-diferencias" onClick={irA('garmin-diferencias')}>
              Conflictos: {estado.conflictos}
            </a>
            <a className="underline" href="#garmin-historial" onClick={irA('garmin-historial')}>
              Resultados inciertos: {estado.inciertas}
            </a>
          </p>
        )}
        {error && <p className="text-warn mb-2">{comoApiError(error).message}</p>}
        <p className="text-suave mb-2">
          {descarga?.consultadaEn
            ? `Última descarga: ${fFechaHora(descarga.consultadaEn)}, del ${fDiaLargo(descarga.desde)} al ${fDiaLargo(
                descarga.hasta,
              )}.`
            : 'Todavía no se ha descargado nada.'}
          {estado?.comparacion ? ` Última comparación: ${fFechaHora(estado.comparacion.comparadaEn)}.` : ''}
        </p>
        {descarga && !descarga.actualizada && (
          <p className="text-warn mb-2">El último intento de descarga falló: lo que se ve no está actualizado.</p>
        )}
        <div className="flex flex-wrap items-end gap-2">
          <label className="flex min-w-0 flex-col">
            <span className="text-sm">Desde</span>
            <Input type="date" value={desde} onChange={(e) => setDesde(e.target.value)} />
          </label>
          <label className="flex min-w-0 flex-col">
            <span className="text-sm">Hasta</span>
            <Input type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} />
          </label>
          <Button disabled={!valido || descargando} onClick={() => void descargar()}>
            {descargando ? 'Descargando…' : 'Descargar plan desde Garmin'}
          </Button>
        </div>
        {aviso && (
          <p role="status" className="mt-2">
            {aviso}
          </p>
        )}
        {sesiones.length > 0 && (
          <ul className="mt-3 flex flex-col gap-2">
            {sesiones.map((s) => (
              <Sesion key={s.id} s={s} />
            ))}
          </ul>
        )}
      </Card>
      <ComparacionPlanGarmin intervalo={{ desde, hasta }} />
      <HistorialSincronizacion />
    </>
  );
}

// El enrutado usa la almohadilla de la dirección: un ancla normal cambiaría de pestaña
function irA(id: string) {
  return (e: { preventDefault(): void }) => {
    e.preventDefault();
    const destino = document.getElementById(id);
    destino?.scrollIntoView({ block: 'start' });
    destino?.setAttribute('tabindex', '-1');
    destino?.focus();
  };
}
