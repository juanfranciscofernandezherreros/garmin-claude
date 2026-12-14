import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Drawer } from '@/components/common/Drawer';
import { Steps } from '@/components/common/Steps';
import { Table, Td, Th } from '@/components/common/Table';
import { Button } from '@/components/ui/button';
import { textoPaso } from '@/features/entrenamientos/pasos';
import { esFuerza, CUMPLIMIENTO, procedencia, type Entrada } from '@/features/plan/dia';
import { fD, fDiaLargo, fR } from '@/utils/format';
import { useFicha } from './useFicha';

type Hechas = Vistas['hechas'][string];

function Hecho({ hechas }: { hechas: Hechas }) {
  const { abrirActividad } = useFicha();
  if (!hechas.length) return null;
  return (
    <Card title="Hecho" className="mt-3">
      {hechas.map((h) => (
        <button
          key={h.id}
          type="button"
          className="text-acento block min-h-6 py-1 text-left"
          onClick={() => abrirActividad(h.id)}
        >
          {h.texto} →
        </button>
      ))}
    </Card>
  );
}

/** La previsión del plan base, con todo su detalle. */
function Base({ v, fecha }: { v: Vistas; fecha: string }) {
  const p = v.agenda.find((d) => d.fecha === fecha);
  if (!p) return null;
  return (
    <>
      <p className="text-suave mb-3">
        {fD(fecha)}
        {p.km ? ` · ${fR(p.km)} km` : ''}
        {p.semana != null ? ` · Semana ${p.semana}` : ''} · {p.macro}
        {p.etiqueta}
      </p>
      <Card title="Qué hacer">
        <Steps color={p.color} pasos={p.pasos.map((x) => [x.titulo, x.texto] as const)} />
      </Card>
      {p.kmAKm && (
        <Card title="Km a km" className="mt-3">
          <Table etiqueta="Ritmo kilómetro a kilómetro">
            <thead>
              <tr>
                {['Km', 'Ritmo', 'Acumulado', 'Tramo'].map((c) => (
                  <Th key={c}>{c}</Th>
                ))}
              </tr>
            </thead>
            <tbody>
              {v.planPestana.zaraKm.map((z, i) => (
                <tr key={i}>
                  <Td>{i + 1}</Td>
                  <Td>{z.ritmo}</Td>
                  <Td>{z.acumulado}</Td>
                  <Td className="whitespace-normal">{z.tramo}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card>
      )}
      {p.comida && (
        <Card title="Alimentación" className="mt-3 border-l-4" style={{ borderLeftColor: p.comida.color }}>
          Día <b>{p.comida.nombre.toLowerCase()}</b> · {p.comida.kcal} kcal · carbohidratos {p.comida.hc} · proteína
          ~140 g{p.comida.motivo && <span className="text-suave"> (sin déficit: {p.comida.motivo})</span>}
        </Card>
      )}
    </>
  );
}

/** Una sesión publicada desde Entrenamientos, tal como se confirmó. */
function Publicada({ e }: { e: Entrada }) {
  const { abrirActividad } = useFicha();
  const actividad = e.actividadId;
  return (
    <>
      <p className="text-suave mb-3">
        {fD(e.fecha)} · {procedencia(e)}
        {e.estado === 'programada' && !esFuerza(e) ? ' · programada en Garmin Connect' : ''}
      </p>
      {e.aviso && <p className="text-warn mb-3">{e.aviso}</p>}
      {CUMPLIMIENTO[e.cumplimiento] && <p className="mb-3 font-medium">{CUMPLIMIENTO[e.cumplimiento]}</p>}
      <Card title="Qué hacer">
        {esFuerza(e) ? (
          <p>Entrenamiento de fuerza de 50 min</p>
        ) : e.detalleDisponible ? (
          <ol className="list-decimal pl-5 break-words">
            {e.pasos.map((p, i) => (
              <li key={i}>{textoPaso(p)}</li>
            ))}
          </ol>
        ) : (
          <p className="text-suave">Detalle original no disponible</p>
        )}
      </Card>
      {actividad != null && (
        <Button className="mt-3" onClick={() => abrirActividad(actividad)}>
          Ver la actividad
        </Button>
      )}
    </>
  );
}

/** La ficha de un día: con una sola sesión, su detalle; con varias, la lista para elegir (spec 0099). */
export function FichaSesion({ v, fecha }: { v: Vistas; fecha: string }) {
  const { entrada, cerrar, abrirEntrada, abrirSesion } = useFicha();
  const dia = v.planPestana.diasPorFecha[fecha];
  if (!dia) return null;
  const entradas = [...dia.sesiones, ...dia.pendientes];
  const hechas = v.hechas[fecha] ?? [];
  // Una identidad que no existe vuelve al día: no se elige otra sesión en su lugar
  const elegida = entrada ? entradas.find((e) => e.id === entrada) : entradas.length === 1 ? entradas[0] : undefined;

  if (elegida) {
    return (
      <Drawer titulo={elegida.titulo} onClose={cerrar}>
        {entradas.length > 1 && (
          <Button className="mb-3" onClick={() => abrirSesion(fecha)}>
            Ver todo el día
          </Button>
        )}
        {elegida.origen === 'base' ? <Base v={v} fecha={fecha} /> : <Publicada e={elegida} />}
        <Hecho hechas={hechas} />
      </Drawer>
    );
  }
  return (
    <Drawer titulo={fDiaLargo(fecha)} onClose={cerrar}>
      {entradas.length > 0 && (
        <ul className="flex flex-col gap-2">
          {entradas.map((e) => (
            <li key={e.id}>
              <button
                type="button"
                className="bg-tarjeta border-borde block w-full rounded-xl border border-l-4 p-3 text-left"
                style={{ borderLeftColor: e.color }}
                onClick={() => abrirEntrada(fecha, e.id)}
              >
                <span className="block font-semibold break-words">
                  {e.icono} {e.titulo}
                  {e.km ? ` · ${fR(e.km)} km` : ''}
                </span>
                <span className="text-suave block text-sm">
                  {procedencia(e)}
                  {CUMPLIMIENTO[e.cumplimiento] ? ` · ${CUMPLIMIENTO[e.cumplimiento]}` : ''}
                </span>
                {e.aviso && <span className="text-warn block text-sm">{e.aviso}</span>}
              </button>
            </li>
          ))}
        </ul>
      )}
      {!entradas.length && !hechas.length && <p className="text-suave">Nada ese día.</p>}
      {!entradas.length && hechas.length > 0 && <p className="text-suave">Fuera del plan.</p>}
      <Hecho hechas={hechas} />
    </Drawer>
  );
}
