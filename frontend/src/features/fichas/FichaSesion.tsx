import type { Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Drawer } from '@/components/common/Drawer';
import { Steps } from '@/components/common/Steps';
import { Table, Td, Th } from '@/components/common/Table';
import { fD, fR } from '@/utils/format';
import { useFicha } from './useFicha';

export function FichaSesion({ v, fecha }: { v: Vistas; fecha: string }) {
  const { cerrar, abrirActividad } = useFicha();
  const p = v.agenda.find((d) => d.fecha === fecha);
  if (!p) return null;
  const hechas = v.hechas[fecha] ?? [];
  return (
    <Drawer titulo={p.titulo ?? 'Sesión'} onClose={cerrar}>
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
      {hechas.length > 0 && (
        <Card title="Hecho" className="mt-3">
          {hechas.map((h) => (
            <button
              key={h.id}
              type="button"
              className="text-acento block py-1 text-left"
              onClick={() => abrirActividad(h.id)}
            >
              {h.texto} →
            </button>
          ))}
        </Card>
      )}
    </Drawer>
  );
}
