// Diferencias entre PLAN y Garmin, con su decisión (spec 0100). Aquí no se calcula nada: las categorías, lo que cabe
// decidir y los bloqueos vienen del backend. Sin elegir, nada se aplica.
import { useState } from 'react';
import { comoApiError } from '@/api/errors';
import { Card } from '@/components/common/Card';
import { Select } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import { fDiaLargo, fFechaHora } from '@/utils/format';
import { compararPlan, type Decision, type Diferencia, type Intervalo } from './api';
import { textoOperacion } from './EstadoSincronizacion';
import { SincronizarPlanGarmin } from './SincronizarPlanGarmin';
import { useDiferencias, useRecargaPlanGarmin } from './usePlanGarmin';

export const TIPO: Record<Diferencia['tipo'], string> = {
  coincidente: 'Coincidente',
  solo_local: 'Solo en el plan',
  solo_garmin: 'Solo en Garmin',
  modificada: 'Modificada',
  cancelada: 'Cancelada',
  posible_duplicado: 'Posible duplicado',
  conflicto: 'Conflicto',
};
const DECISION: Record<Decision, string> = {
  conservar_plan: 'Conservar PLAN',
  conservar_garmin: 'Conservar Garmin',
  conservar_ambas: 'Conservar ambas',
  cancelar: 'Cancelar la sesión',
};

function Lado({ nombre, lado }: { nombre: string; lado: Diferencia['local'] }) {
  return (
    <p className="break-words">
      <span className="text-suave">{nombre}: </span>
      {lado
        ? `${lado.titulo}, ${fDiaLargo(lado.fecha)}${lado.cancelada ? ' (cancelada)' : ''}${
            lado.conPasos ? '' : ' (sin pasos)'
          }`
        : 'no está'}
    </p>
  );
}

function Fila({ d, elegida, elegir }: { d: Diferencia; elegida: string; elegir(v: string): void }) {
  const opcion = d.opciones.find((o) => o.decision === elegida);
  const titulo = d.local?.titulo ?? d.garmin?.titulo ?? '';
  return (
    <li className="border-borde rounded-lg border p-3">
      <p className="font-semibold break-words">
        {TIPO[d.tipo]} · {titulo}
      </p>
      <p className="text-suave text-sm">{d.motivo}</p>
      <Lado nombre="PLAN" lado={d.local} />
      <Lado nombre="Garmin" lado={d.garmin} />
      {d.bloqueo && <p className="text-warn">{d.bloqueo}</p>}
      {d.opciones.length > 0 && (
        <label className="mt-2 flex flex-wrap items-center gap-2">
          <span>Qué hacer</span>
          <Select aria-label={`Qué hacer con ${titulo}`} value={elegida} onChange={(e) => elegir(e.target.value)}>
            <option value="">Sin decidir</option>
            {d.opciones.map((o) => (
              <option key={o.decision} value={o.decision}>
                {DECISION[o.decision]}
              </option>
            ))}
          </Select>
        </label>
      )}
      {d.sugerida && !elegida && <p className="text-suave text-sm">Sugerencia: {DECISION[d.sugerida]}.</p>}
      {opcion && (
        <p className="text-sm">
          {opcion.operaciones.length
            ? `Se hará: ${opcion.operaciones.map(textoOperacion).join(' y ')}.`
            : 'No se escribe nada.'}
        </p>
      )}
      {!elegida && d.decision && <p className="text-suave text-sm">Decidido antes: {DECISION[d.decision]}.</p>}
    </li>
  );
}

export function ComparacionPlanGarmin({ intervalo }: { intervalo: Intervalo }) {
  const { data, error } = useDiferencias();
  const recargar = useRecargaPlanGarmin();
  const [filtro, setFiltro] = useState<'pendientes' | Diferencia['tipo']>('pendientes');
  const [elegidas, setElegidas] = useState<Record<string, Decision>>({});
  const [comparando, setComparando] = useState(false);
  const [aviso, setAviso] = useState('');

  const comparar = async () => {
    setAviso('');
    setComparando(true);
    try {
      await compararPlan(intervalo);
      setElegidas({});
      await recargar();
    } catch (e) {
      setAviso(comoApiError(e).message);
    } finally {
      setComparando(false);
    }
  };

  const todas = data?.diferencias ?? [];
  const lista = todas.filter((d) =>
    filtro === 'pendientes' ? d.tipo !== 'coincidente' && d.decision !== 'conservar_ambas' : d.tipo === filtro,
  );
  const selecciones = todas.flatMap((d) => (elegidas[d.id] ? [{ diferenciaId: d.id, decision: elegidas[d.id]! }] : []));

  return (
    <Card title="Sincronizar plan" id="garmin-diferencias" className="md:col-span-12">
      <p className="text-suave mb-2">
        Compara el plan con lo descargado. No se escribe nada hasta que elijas los cambios y los confirmes.
      </p>
      <Button disabled={comparando} onClick={() => void comparar()}>
        {comparando ? 'Comparando…' : 'Sincronizar plan'}
      </Button>
      {aviso && (
        <p role="status" className="mt-2">
          {aviso}
        </p>
      )}
      {error && <p className="text-warn mt-2">{comoApiError(error).message}</p>}
      {data?.comparadaEn && (
        <>
          <p className="text-suave mt-2 text-sm">
            Comparado el {fFechaHora(data.comparadaEn)}
            {data.actualizada ? '' : ' con una copia que no está al día'}.
          </p>
          <label className="mt-2 flex flex-wrap items-center gap-2">
            <span>Ver</span>
            <Select
              aria-label="Filtrar las diferencias"
              value={filtro}
              onChange={(e) => setFiltro(e.target.value as typeof filtro)}
            >
              <option value="pendientes">Por decidir</option>
              {(Object.keys(TIPO) as Diferencia['tipo'][]).map((t) => (
                <option key={t} value={t}>
                  {TIPO[t]} ({todas.filter((d) => d.tipo === t).length})
                </option>
              ))}
            </Select>
          </label>
          {lista.length ? (
            <ul className="mt-2 flex flex-col gap-2">
              {lista.map((d) => (
                <Fila
                  key={d.id}
                  d={d}
                  elegida={elegidas[d.id] ?? ''}
                  elegir={(v) =>
                    setElegidas((previas) => {
                      const nuevas = { ...previas };
                      if (v) nuevas[d.id] = v as Decision;
                      else delete nuevas[d.id];
                      return nuevas;
                    })
                  }
                />
              ))}
            </ul>
          ) : (
            <p className="text-suave mt-2">No hay nada en esta lista.</p>
          )}
        </>
      )}
      <SincronizarPlanGarmin selecciones={selecciones} onHecho={() => setElegidas({})} />
    </Card>
  );
}
