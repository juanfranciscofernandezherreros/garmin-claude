import type { Esquemas } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card } from '@/components/common/Card';
import { Table, Td, Th } from '@/components/common/Table';
import { fD, fN, fP, fR, fT } from '@/utils/format';

function CambioVo2({ c, texto }: { c: Esquemas['CambioVo2']; texto: string }) {
  const tono = c.d > 0 ? 'text-ok' : c.d < 0 ? 'text-bad' : 'text-suave';
  return (
    <p>
      <b className={tono}>{c.d > 0 ? `+${fR(c.d)}` : c.d < 0 ? `−${fR(Math.abs(c.d))}` : '='}</b>{' '}
      <span className="text-suave">
        {texto} ({fD(c.fecha)})
      </span>
    </p>
  );
}

export function Vo2({ v }: { v: Esquemas['Vo2Vista'] }) {
  return (
    <Card title="VO2 max · carrera" className="md:col-span-6">
      <p className="text-3xl font-bold">{fR(v.valor)}</p>
      <CambioVo2 c={v.tresMeses} texto="en 3 meses" />
      <CambioVo2 c={v.unAnyo} texto="en un año" />
      <TimeSeriesChart
        titulo="VO2 max"
        alto={150}
        x={v.serie.map((p) => fD(p.fecha))}
        series={[{ nombre: 'VO2 max', color: '#0ea5e9', y: v.serie.map((p) => p.valor), formato: (n) => fN(n) }]}
      />
    </Card>
  );
}

function Dif({ d }: { d: number | null }) {
  if (d == null) return <>–</>;
  return (
    <span className={d < 0 ? 'text-ok' : d > 0 ? 'text-bad' : 'text-suave'}>
      {d < 0 ? '−' : d > 0 ? '+' : ''}
      {fT(Math.abs(d))}
    </span>
  );
}

export function Prediccion({ p }: { p: Esquemas['PrediccionVista'] }) {
  return (
    <Card title="Predicción de carrera · Garmin" className="md:col-span-6">
      <Table etiqueta="Predicción de carrera por distancia">
        <thead>
          <tr>
            {['Distancia', 'Tiempo', 'Ritmo', 'vs 3 meses', 'vs 1 año'].map((c) => (
              <Th key={c}>{c}</Th>
            ))}
          </tr>
        </thead>
        <tbody>
          {p.filas.map((f) => (
            <tr key={f.clave}>
              <Td>
                <b>{f.nombre}</b>
              </Td>
              <Td>
                <b>{f.t ? fT(f.t) : '–'}</b>
              </Td>
              <Td>{f.t ? `${fP(f.metros / f.t)} /km` : '–'}</Td>
              <Td>
                <Dif d={f.tresMeses} />
              </Td>
              <Td>
                <Dif d={f.unAnyo} />
              </Td>
            </tr>
          ))}
        </tbody>
      </Table>
      <p className="text-suave mt-2">{p.nota}</p>
      {p.serie.length > 1 && (
        <>
          <p className="text-suave mt-2">Evolución de la predicción de la media:</p>
          <TimeSeriesChart
            titulo="Predicción de la media maratón"
            alto={150}
            invertido
            x={p.serie.map((s) => fD(s.fecha))}
            series={[
              { nombre: 'Media maratón', color: '#6366f1', y: p.serie.map((s) => s.media), formato: (n) => fT(n) },
            ]}
          />
        </>
      )}
    </Card>
  );
}
