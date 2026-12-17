// Mediciones de la báscula. Las diferencias y su estado vienen del backend. La web no escribe pesos.
import type { Esquemas, Vistas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { ConParciales } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { Table, Td, Th } from '@/components/common/Table';
import { fD, fDiaCorto, fDiaLargo, fN } from '@/utils/format';
import { WeightCharts } from './WeightCharts';

const valor = (v: number | null | undefined, dec: number) => (v == null ? '–' : fN(v, dec));

function Diferencia({ c }: { c: Esquemas['CampoPeso'] }) {
  if (c.desde == null) return <span className="text-suave">primera medición</span>;
  if (!c.dif) return <span className="text-suave">= desde el {fDiaCorto(c.desde)}</span>;
  const tono = c.estado === 'ok' ? 'text-ok' : c.estado === 'bad' ? 'text-bad' : 'text-suave';
  return (
    <>
      <span className={`${tono} font-semibold`}>
        {c.dif > 0 ? '▲ +' : '▼ −'}
        {fN(Math.abs(c.dif), c.dec)}
        {c.unidad ? ` ${c.unidad}` : ''}
      </span>{' '}
      <span className="text-suave">desde el {fDiaCorto(c.desde)}</span>
    </>
  );
}

function Peso({ v }: { v: Pick<Vistas, 'peso'> }) {
  const b = v.peso;
  const revision = <p className="text-suave">Revisión de los lunes · próxima: {fDiaLargo(b.proxima)}</p>;
  if (b.vacio || !b.fecha) {
    return (
      <Grid>
        <Card title="Última medición" className="md:col-span-12">
          {revision}
          <EmptyState>{b.aviso}</EmptyState>
        </Card>
      </Grid>
    );
  }
  const columnas = b.columnas ?? [];
  return (
    <Grid>
      <Card title="Última medición" className="border-l-acento border-l-4 md:col-span-12">
        <p>
          <b>{fDiaLargo(b.fecha)}</b> · báscula · {b.mediciones} {b.mediciones === 1 ? 'medición' : 'mediciones'}
        </p>
        {revision}
      </Card>
      {(b.campos ?? []).map((c) => (
        <Card key={c.clave} className="md:col-span-3">
          <p className="text-2xl font-bold">
            {valor(c.valor, c.dec)} {c.unidad && <small className="text-suave text-sm">{c.unidad}</small>}
          </p>
          <p>{c.nombre}</p>
          <p className="text-xs">
            <Diferencia c={c} />
          </p>
        </Card>
      ))}
      {b.series && <WeightCharts series={b.series} />}
      <Card title="Historial de la báscula" className="md:col-span-12">
        <Table etiqueta="Historial de la báscula">
          <thead>
            <tr>
              <Th>Fecha</Th>
              {columnas.map((c) => (
                <Th key={c.clave}>
                  {c.nombre}
                  {c.unidad ? ` (${c.unidad})` : ''}
                </Th>
              ))}
            </tr>
          </thead>
          <tbody>
            {(b.historial ?? []).map((m) => (
              <tr key={m.fecha}>
                <Td>{fD(m.fecha)}</Td>
                {columnas.map((c) => (
                  <Td key={c.clave}>
                    {valor((m as Record<string, number | string | null>)[c.clave] as number | null, c.dec)}
                  </Td>
                ))}
              </tr>
            ))}
          </tbody>
        </Table>
      </Card>
    </Grid>
  );
}

export function PesoPage() {
  return <ConParciales>{(v) => <Peso v={v} />}</ConParciales>;
}
